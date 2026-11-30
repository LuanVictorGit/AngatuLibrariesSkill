"""Fixes Tencent-Hunyuan/Hunyuan3D-2.1 needs to build and run on Windows with a small GPU.
Idempotent: each fix reports applied, already there, or target changed (check by hand).

Usage: python patch_hunyuan.py [repo_root]   (default: ~/tools/Hunyuan3D-2.1)
"""
import os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/tools/Hunyuan3D-2.1')
ok = True


def edit(rel, fn, desc):
    global ok
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print(f'  MISSING  {rel}'); ok = False; return
    s = open(p, encoding='utf-8').read()
    n = fn(s)
    if n is None:
        print(f'  CHANGED  {desc} ({rel}): pattern not found, check by hand'); ok = False
    elif n == s:
        print(f'  ok       {desc}')
    else:
        open(p, 'w', encoding='utf-8').write(n); print(f'  applied  {desc}')


def replace_once(old, new):
    def f(s):
        if new in s:
            return s
        return s.replace(old, new) if old in s else None
    return f


# 1. MSVC: a narrowing conversion in torch::zeros({size_t, ...}) is error C2398 -> cast to int64_t
def narrowing(s):
    def fix(m):
        items = [x.strip() for x in m.group(2).split(',')]
        items = [x if x.startswith('(int64_t)') else f'(int64_t)({x})' for x in items]
        return 'torch::' + m.group(1) + '({' + ', '.join(items) + '}'
    return re.sub(r'torch::(zeros|empty|ones|full)\(\{([^{}]+)\}', fix, s)


# 2. Windows: long is 32-bit -> data_ptr<long> does not link (LNK2001). Everything becomes int64_t.
def long64(s):
    return re.sub(r'\blong\b(?! long)', 'int64_t', s)


for f in ('grid_neighbor.cpp', 'rasterizer.cpp', 'rasterizer_gpu.cu'):
    rel = f'hy3dpaint/custom_rasterizer/lib/custom_rasterizer_kernel/{f}'
    edit(rel, narrowing, f'int64_t casts in {f}')
    edit(rel, long64, f'long -> int64_t in {f}')

# 3. newer trimesh reads simplify_quadric_decimation(n) as a fraction and fails ("target_reduction")
edit('hy3dpaint/utils/simplify_mesh_utils.py',
     replace_once('simplify_quadric_decimation(target_count)', 'simplify_quadric_decimation(face_count=target_count)'),
     'trimesh face_count=')

# 4. with offload pipeline.device is "meta" -> torch.Generator fails
edit('hy3dpaint/utils/multiview_utils.py',
     replace_once('torch.Generator(device=self.pipeline.device)', 'torch.Generator(device="cuda")'),
     'Generator on cuda')

# 5. with offload vae.device lies: the reference image must go to the execution device
edit('hy3dpaint/hunyuanpaintpbr/pipeline.py',
     replace_once('images_vae.to(device=self.vae.device, dtype=self.unet.dtype)',
                  'images_vae.to(device=self._execution_device, dtype=self.unet.dtype)'),
     'reference image on the execution device')

print('PATCH_OK' if ok else 'PATCH_INCOMPLETE')
sys.exit(0 if ok else 1)
