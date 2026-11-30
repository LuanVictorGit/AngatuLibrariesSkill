"""Image -> textured, rigged, animated 3D character plus an HTML viewer. One command, resumable.

Usage (global Python 3.12 by full path; in Git Bash "python" is the Microsoft Store alias):
  "%LOCALAPPDATA%\\Programs\\Python\\Python312\\python.exe" run_pipeline.py <image> <out_dir>
      [--title "Name"] [--subtitle "text"] [--views 6] [--tex 2048] [--faces 4500] [--no-rig]

Steps (each is skipped when its output exists; delete the file to redo it):
  1 shape.glb           Hunyuan3D Shape 2.1          (~35 min on a GTX 1660 6 GB)
  2 paint/model.obj     Hunyuan3D-Paint 2.1 PBR      (~22 min)
  3 work/high.blend     Blender: clean, 1.40 m, feet on the ground, textures PACKED
  4 work/low.obj        Instant Meshes (quads)
  5 final/*.glb|fbx     Blender: UVs, PBR + normal bake, rig, animations, export
  6 <name>_3d.html      self-contained three.js viewer
"""
import argparse, os, shutil, subprocess, sys, time, glob

HERE = os.path.dirname(os.path.abspath(__file__))
HY = os.environ.get('HY3D_ROOT', os.path.expanduser('~/tools/Hunyuan3D-2.1'))
VPY = os.path.join(HY, '.venv', 'Scripts', 'python.exe')
BLENDER = os.environ.get('BLENDER_EXE', r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe')
IM = os.path.expanduser('~/tools/instant-meshes/Instant Meshes.exe')

ap = argparse.ArgumentParser()
ap.add_argument('image'); ap.add_argument('out')
ap.add_argument('--title', default='Personagem 3D')
ap.add_argument('--subtitle', default='Gerado a partir de uma imagem, texturizado em PBR, com rig e animações.')
ap.add_argument('--views', type=int, default=6)
ap.add_argument('--tex', type=int, default=2048)
ap.add_argument('--faces', type=int, default=4500, help='Instant Meshes target; pure-quad output is ~4x this')
ap.add_argument('--no-rig', action='store_true')
a = ap.parse_args()

OUT = os.path.abspath(a.out)
for d in ('paint', 'work', 'final', 'logs'):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)
P = lambda *p: os.path.join(OUT, *p)


def log(msg):
    print(time.strftime('[%H:%M:%S] ') + msg, flush=True)


def run(name, cmd, cwd=None, ok_marker=None):
    lf = P('logs', name + '.log')
    log(f'{name}: running (log at {lf})')
    t = time.time()
    with open(lf, 'w', encoding='utf-8', errors='replace') as f:
        r = subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    txt = open(lf, encoding='utf-8', errors='replace').read()
    if r.returncode != 0 or (ok_marker and ok_marker not in txt):
        tail = '\n'.join(txt.replace('\r', '\n').splitlines()[-25:])
        sys.exit(f'\n{name} FAILED (exit {r.returncode}). Log tail:\n{tail}')
    log(f'{name}: ok in {(time.time() - t) / 60:.1f} min')


def cuda_ok():
    r = subprocess.run([VPY, '-c', 'import torch;a=torch.ones(64,64,device="cuda");print((a@a).sum().item())'],
                       capture_output=True, text=True)
    return r.returncode == 0, r.stderr


# ---------------------------------------------------------------- checks
for p, what in ((VPY, 'Hunyuan3D 2.1 (run hunyuan/install_hunyuan3d.py)'), (BLENDER, 'Blender 5.2+')):
    if not os.path.exists(p):
        sys.exit(f'Missing {what}: {p}')
if not os.path.exists(IM):
    log('Instant Meshes missing: downloading the official binary')
    os.makedirs(os.path.dirname(IM), exist_ok=True)
    z = os.path.join(os.path.dirname(IM), 'im.zip')
    subprocess.run(['curl', '-sL', '-o', z,
                    'https://instant-meshes.s3.eu-central-1.amazonaws.com/Release/instant-meshes-windows.zip'], check=True)
    shutil.unpack_archive(z, os.path.dirname(IM)); os.remove(z)

ok, err = cuda_ok()
if not ok and '1114' in err:
    # a force-killed process can leave a corrupt cached image of cublasLt in Windows: recreating the file fixes it
    log('cuBLAS error 1114: recreating the cuBLAS DLLs')
    lib = os.path.join(HY, '.venv', 'Lib', 'site-packages', 'torch', 'lib')
    for f in ('cublasLt64_12.dll', 'cublas64_12.dll'):
        src = os.path.join(lib, f)
        shutil.copyfile(src, src + '.new'); os.replace(src, src + '.old'); os.replace(src + '.new', src)
        try:
            os.remove(src + '.old')
        except OSError:
            pass
    ok, err = cuda_ok()
if not ok:
    sys.exit('CUDA does not work in the Hunyuan3D venv:\n' + err[-1500:])

# ---------------------------------------------------------------- 1. shape
shape = P('shape.glb')
if not os.path.exists(shape):
    run('1_shape', [VPY, '-u', os.path.join(HERE, 'hunyuan', 'gen_shape.py'), os.path.abspath(a.image), shape],
        ok_marker='SHAPE_OK')
rgba = P('shape_rgba.png')

# ---------------------------------------------------------------- 2. paint
paint = P('paint', 'model.obj')
if not os.path.exists(paint):
    run('2_paint', [VPY, '-u', os.path.join(HERE, 'hunyuan', 'gen_paint.py'), shape, rgba, paint,
                    '--views', str(a.views), '--tex', str(a.tex * 2)], ok_marker='PAINT_OK')

# ---------------------------------------------------------------- 3. prep in Blender
high_blend, high_obj = P('work', 'high.blend'), P('work', 'high.obj')
if not os.path.exists(high_blend):
    run('3_prep', [BLENDER, '-b', '--python', os.path.join(HERE, 'blender', '01_prep_high.py'), '--',
                   paint, high_blend, high_obj], ok_marker='PREP_OK')

# ---------------------------------------------------------------- 4. retopology
low = P('work', 'low.obj')
if not os.path.exists(low):
    # Instant Meshes cannot open a path with a space: run inside the folder with relative names
    run('4_retopo', [IM, '-o', 'low.obj', '-f', str(a.faces), '-d', '-S', '2', '-r', '4', '-p', '4', 'high.obj'],
        cwd=P('work'))

# ---------------------------------------------------------------- 5. bake, rig, animation, export
glb = P('final', 'modelo_animado.glb')
if not os.path.exists(glb):
    env = dict(os.environ)
    if a.no_rig:
        env['MODEL3D_NO_RIG'] = '1'
    log('5_final: running')
    t = time.time()
    lf = P('logs', '5_final.log')
    with open(lf, 'w', encoding='utf-8', errors='replace') as f:
        r = subprocess.run([BLENDER, '-b', '--python', os.path.join(HERE, 'blender', '02_final.py'), '--',
                            high_blend, low, P('final'), str(a.tex)], stdout=f, stderr=subprocess.STDOUT, env=env)
    if r.returncode != 0 or 'FINAL_OK' not in open(lf, encoding='utf-8', errors='replace').read():
        sys.exit(f'5_final FAILED, see {lf}')
    log(f'5_final: ok in {(time.time() - t) / 60:.1f} min')

# ---------------------------------------------------------------- 6. viewer
slug = os.path.splitext(os.path.basename(a.image))[0]
html = P(f'{slug}_3d.html')
run('6_viewer', [VPY, os.path.join(HERE, '04_viewer.py'), glb, html, '--title', a.title, '--subtitle', a.subtitle],
    ok_marker='HTML_OK')
log('PIPELINE_OK -> ' + html)
