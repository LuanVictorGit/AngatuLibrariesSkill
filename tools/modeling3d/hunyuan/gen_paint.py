"""Hunyuan3D-Paint 2.1 (PBR) on a 6 GB GPU, in fp32: per-layer UNet offload, the triple CFG batch split in three,
allocator cache released, encoders and DINOv2 on the GPU only while used.
Usage: gen_paint.py <shape.glb> <shape_rgba.png> <out.obj> [--views 6] [--tex 4096]  (saved at tex/2)."""
import os, sys, time, argparse
ROOT = os.environ.get('HY3D_ROOT', os.path.expanduser('~/tools/Hunyuan3D-2.1'))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'hy3dpaint'))
sys.path.insert(0, ROOT)
W = os.path.join(ROOT, 'weights')

try:
    from torchvision_fix import apply_fix
    apply_fix()
except Exception as e:
    print('torchvision_fix:', e)

import types
sys.modules.setdefault('bpy', types.ModuleType('bpy'))  # the GLB is made in Blender afterwards
import torch
from omegaconf import OmegaConf
from diffusers import DiffusionPipeline, UniPCMultistepScheduler
import utils.multiview_utils as mvu
from textureGenPipeline import Hunyuan3DPaintPipeline, Hunyuan3DPaintConfig

ap = argparse.ArgumentParser()
ap.add_argument('mesh'); ap.add_argument('image'); ap.add_argument('out')
ap.add_argument('--views', type=int, default=6)
ap.add_argument('--res', type=int, default=512)
ap.add_argument('--tex', type=int, default=2048)
a = ap.parse_args()


def _init(self, config):
    self.device = config.device
    self.cfg = OmegaConf.load(config.multiview_cfg_path)
    self.mode = self.cfg.model.params.stable_diffusion_config.custom_pipeline[2:]
    model_path = os.path.join(W, 'Hunyuan3D-2.1', 'hunyuan3d-paintpbr-v2-1')
    pipe = DiffusionPipeline.from_pretrained(model_path, custom_pipeline=os.path.join(ROOT, 'hy3dpaint', 'hunyuanpaintpbr'),
                                             torch_dtype=torch.float32)
    pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config, timestep_spacing='trailing')
    pipe.set_progress_bar_config(disable=False)
    pipe.eval()
    setattr(pipe, 'view_size', self.cfg.model.params.get('view_size', 320))
    # the UNet (3.9 GB fp32) lives in RAM; each layer is copied to the GPU only for its own forward
    pipe.enable_model_cpu_offload()
    from accelerate.hooks import remove_hook_from_module
    remove_hook_from_module(pipe.unet, recurse=True)
    cuda = torch.device('cuda')
    def _pre(m, args, kwargs=None):
        for t, c in m._cpu_copies:
            t.data = c.to(cuda, non_blocking=True)
    _cnt = [0, time.time()]
    def _post(m, args, out):
        for t, c in m._cpu_copies:
            t.data = c
        _cnt[0] += 1
        if torch.cuda.memory_reserved() - torch.cuda.memory_allocated() > 0.8e9:
            torch.cuda.empty_cache()  # without this the allocator cache swells to 15 GB and Windows spills VRAM into shared RAM
        if _cnt[0] % 100 == 0:
            print(f"[mem] calls {_cnt[0]} {m.__class__.__name__} {time.time()-_cnt[1]:.0f}s allocated {torch.cuda.memory_allocated()/1e9:.2f} reserved {torch.cuda.memory_reserved()/1e9:.2f} peak {torch.cuda.max_memory_allocated()/1e9:.2f} GB", flush=True)
        return out
    n = 0
    for m in pipe.unet.modules():
        own = list(m.parameters(recurse=False)) + list(m.buffers(recurse=False))
        for t in own:
            if t.numel() < 2_000_000:  # small tensors (learned embeddings, norms, biases) stay on the GPU
                t.data = t.data.to(cuda)
        own = [t for t in own if t.numel() >= 2_000_000]
        if not own:
            continue
        m._cpu_copies = [(t, t.data.pin_memory()) for t in own]
        for t, c in m._cpu_copies:
            t.data = c
        m.register_forward_pre_hook(_pre)
        m.register_forward_hook(_post)
        n += 1
    print('layers offloaded:', n, flush=True)
    def _unet_pre(m, args, kwargs=None):
        moved = False
        for nm in ('text_encoder', 'image_encoder', 'vae'):
            comp = getattr(pipe, nm, None)
            if comp is not None and any(p_.device.type == 'cuda' for p_ in comp.parameters()):
                comp.to('cpu'); moved = True
        if moved:
            torch.cuda.empty_cache()
            print(f'[mem] encoders/VAE moved off the GPU, allocated {torch.cuda.memory_allocated()/1e9:.2f} GB', flush=True)
    pipe.unet.register_forward_pre_hook(_unet_pre)
    # triple CFG (uncond / image / image+text) runs as 3 batch-1 calls: a third of the memory, same math
    _orig_fwd = pipe.unet.forward
    def _split_fwd(sample, timestep, encoder_hidden_states, *args, **kw):
        if sample.shape[0] != 3:
            return _orig_fwd(sample, timestep, encoder_hidden_states, *args, **kw)
        cache = kw.setdefault('cache', {})
        outs = []
        for i in range(3):
            sl = lambda x: x[i:i + 1] if torch.is_tensor(x) and x.dim() > 0 and x.shape[0] == 3 else x
            kw2 = {k: sl(v) for k, v in kw.items()}
            kw2['cache'] = cache
            cache.pop('dino_hidden_states_proj', None)  # differs between branches (zeros vs DINO)
            o = _orig_fwd(sl(sample), timestep, sl(encoder_hidden_states), *args, **kw2)
            outs.append(o[0] if isinstance(o, (tuple, list)) else o.sample)
        return (torch.cat(outs, dim=0),)
    pipe.unet.forward = _split_fwd
    def _fix(m, args):
        # code outside the UNet moves small weights back to the CPU; put them on the GPU at forward time
        for t in list(m.parameters(recurse=False)) + list(m.buffers(recurse=False)):
            if t.device.type != 'cuda':
                t.data = t.data.to(cuda)
        return tuple(x.to(cuda) if torch.is_tensor(x) and x.device.type != 'cuda' else x for x in args)
    for m in pipe.unet.modules():
        if list(m.parameters(recurse=False)) or list(m.buffers(recurse=False)):
            m.register_forward_pre_hook(_fix)
    from diffusers.models.attention import BasicTransformerBlock
    k = 0
    for m in pipe.unet.modules():
        if isinstance(m, BasicTransformerBlock):
            m.set_chunk_feed_forward(64, 1); k += 1
    print('transformer blocks with chunked FF:', k, flush=True)
    try:
        pipe.vae.enable_slicing()
    except Exception:
        pass
    self.pipeline = pipe
    if getattr(pipe.unet, 'use_dino', False):
        from hunyuanpaintpbr.unet.modules import Dino_v2
        dino = Dino_v2(os.path.join(W, 'dinov2-giant')).to(torch.float32)
        dev = torch.device('cuda')

        def run(img, _d=dino):
            _d.to(dev)
            out = _d(img).to(dev)
            _d.to('cpu'); torch.cuda.empty_cache()
            return out
        self.dino_v2 = run


mvu.multiviewDiffusionNet.__init__ = _init

import utils.image_super_utils as isu
def _sr_init(self, config):
    from realesrgan import RealESRGANer
    from basicsr.archs.rrdbnet_arch import RRDBNet
    m = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
    self.upsampler = RealESRGANer(scale=4, model_path=config.realesrgan_ckpt_path, model=m, tile=256, tile_pad=10, pre_pad=0, half=False)
isu.imageSuperNet.__init__ = _sr_init

conf = Hunyuan3DPaintConfig(a.views, a.res)
conf.realesrgan_ckpt_path = os.path.join(ROOT, 'hy3dpaint', 'ckpt', 'RealESRGAN_x4plus.pth')
conf.multiview_cfg_path = os.path.join(ROOT, 'hy3dpaint', 'cfgs', 'hunyuan-paint-pbr.yaml')
conf.custom_pipeline = os.path.join(ROOT, 'hy3dpaint', 'hunyuanpaintpbr')
conf.texture_size = a.tex
conf.render_size = 2048

t0 = time.time()
paint = Hunyuan3DPaintPipeline(conf)
print(f'models loaded in {time.time()-t0:.0f}s', flush=True)
t1 = time.time()
from torch.nn.attention import sdpa_kernel, SDPBackend
with sdpa_kernel([SDPBackend.EFFICIENT_ATTENTION]):  # never fall back to 'math' attention (O(N^2) memory)
    out = paint(mesh_path=a.mesh, image_path=a.image, output_mesh_path=a.out, save_glb=False)
print(f'texture in {time.time()-t1:.0f}s -> {out}', flush=True)
print('PAINT_OK')
