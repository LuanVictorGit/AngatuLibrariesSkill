"""Hunyuan3D Shape 2.1 on a 6 GB GPU, in fp32: the DiT lives in RAM and each block is copied to the GPU only
for its own forward. Usage: gen_shape.py <image> <out.glb> [--steps 50] [--octree 384] [--seed 1234]
(also writes <out>_rgba.png, the background-removed image Paint needs)."""
import os, sys, time, argparse
ROOT = os.environ.get('HY3D_ROOT', os.path.expanduser('~/tools/Hunyuan3D-2.1'))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'hy3dshape'))
os.environ.setdefault('HY3DGEN_MODELS', os.path.join(ROOT, 'weights'))

import torch
from PIL import Image
from hy3dshape.rembg import BackgroundRemover
from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline

ap = argparse.ArgumentParser()
ap.add_argument('image'); ap.add_argument('out')
ap.add_argument('--steps', type=int, default=50)
ap.add_argument('--octree', type=int, default=384)
ap.add_argument('--chunks', type=int, default=8000)
ap.add_argument('--seed', type=int, default=1234)
a = ap.parse_args()

t0 = time.time()
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('Hunyuan3D-2.1', device='cpu', dtype=torch.float32)
cuda = torch.device('cuda')
pipe.device = cuda
pipe.vae.to(cuda); pipe.conditioner.to(cuda)

# per-block offload: each DiT block goes to the GPU for its forward and back to pinned RAM after
model = pipe.model
pipe.model.eval(); pipe.vae.eval(); pipe.conditioner.eval()
def _pre(mod, args):
    for p, c in mod._cpu_copies:
        p.data = c.to(cuda, non_blocking=True)
def _post(mod, args, out):
    for p, c in mod._cpu_copies:
        p.data = c
    return out
for b in model.blocks:
    b._cpu_copies = [(p, p.data.pin_memory()) for p in list(b.parameters()) + list(b.buffers())]
    for p, c in b._cpu_copies:
        p.data = c
blocks = None
for name in ('blocks',):
    if hasattr(model, name):
        blocks = getattr(model, name)
if blocks is None:
    raise SystemExit('DiT has no .blocks: ' + str([n for n, _ in model.named_children()]))
for b in blocks:
    b.register_forward_pre_hook(_pre)
    b.register_forward_hook(_post)
for n, child in model.named_children():
    if child is not blocks:
        child.to(cuda)
for n, buf in model.named_buffers(recurse=False):
    setattr(model, n, buf.to(cuda))
for n, p in model.named_parameters(recurse=False):
    p.data = p.data.to(cuda)
# the VAE waits in RAM during diffusion; the image encoder leaves the GPU once used
pipe.vae.to('cpu')
_state = {'first': True, 't': time.time(), 'n': 0}
def _dit_pre(mod, args):
    if _state['first']:
        pipe.conditioner.to('cpu'); torch.cuda.empty_cache(); _state['first'] = False
        print(f'diffusion started, VRAM {torch.cuda.memory_allocated()/1e9:.2f} GB', flush=True)
def _dit_post(mod, args, out):
    _state['n'] += 1
    if _state['n'] % 5 == 0:
        torch.cuda.synchronize()
        print(f"step {_state['n']} {time.time()-_state['t']:.0f}s peak {torch.cuda.max_memory_allocated()/1e9:.2f} GB", flush=True)
    return out
model.register_forward_pre_hook(_dit_pre)
model.register_forward_hook(_dit_post)
_orig_export = pipe._export
def _export(*args, **kw):
    torch.cuda.empty_cache(); pipe.vae.to(cuda)
    print('decoding volume...', flush=True)
    return _orig_export(*args, **kw)
pipe._export = _export
print(f'loaded in {time.time()-t0:.0f}s, VRAM {torch.cuda.memory_allocated()/1e9:.2f} GB', flush=True)

img = Image.open(a.image)
if img.mode != 'RGBA' or img.getextrema()[3][0] == 255:
    img = BackgroundRemover()(img.convert('RGB'))
img.save(os.path.splitext(a.out)[0] + '_rgba.png')

t1 = time.time()
mesh = pipe(image=img, num_inference_steps=a.steps, octree_resolution=a.octree,
            num_chunks=a.chunks, generator=torch.manual_seed(a.seed), output_type='trimesh')[0]
print(f'generated in {time.time()-t1:.0f}s: {len(mesh.vertices)} vertices, {len(mesh.faces)} faces', flush=True)
mesh.export(a.out)
print('SHAPE_OK', a.out)
