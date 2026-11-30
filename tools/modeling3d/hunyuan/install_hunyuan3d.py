"""Installs Hunyuan3D 2.1 (Shape + Paint) ready for a small GPU on Windows, in the order that works.
Runs on the global Python 3.12 (standard library only). Steps already done are skipped.

Usage: python install_hunyuan3d.py [--root ~/tools/Hunyuan3D-2.1]

Installs whatever is missing on its own (authorised by the owner, R50), including
VS 2022 Build Tools (C++) and only the compiler part of CUDA 12.4 (one UAC prompt).
"""
import argparse, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--root', default=os.path.expanduser('~/tools/Hunyuan3D-2.1'))
a = ap.parse_args()
ROOT = os.path.abspath(a.root)
VPY = os.path.join(ROOT, '.venv', 'Scripts', 'python.exe')
VCVARS = r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
CUDA = r'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.4'


def step(msg):
    print(f'\n== {msg}', flush=True)


def run(cmd, **kw):
    print('  $', ' '.join(cmd) if isinstance(cmd, list) else cmd, flush=True)
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        sys.exit(f'FAILED (exit {r.returncode}): {cmd}')


def bat(lines):
    """run a short .bat from a path without spaces (cmd /c breaks on a space in the .bat path)."""
    fd, p = tempfile.mkstemp(suffix='.bat', dir=tempfile.gettempdir()); os.close(fd)
    open(p, 'w', encoding='mbcs').write('\r\n'.join(['@echo off'] + lines) + '\r\n')
    try:
        run(['cmd', '/c', p])
    finally:
        os.remove(p)


def pip(*args):
    run([VPY, '-m', 'pip', 'install', '-q', *args])


# ---------------------------------------------------------------- prerequisites
step('prerequisites')
try:
    cc = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total,compute_cap', '--format=csv,noheader'],
                        capture_output=True, text=True).stdout.strip()
except FileNotFoundError:
    sys.exit('No nvidia-smi: an NVIDIA GPU with its driver is required.')
print('  GPU:', cc)
arch = cc.split(',')[-1].strip() if cc else '7.5'
if sys.version_info[:2] != (3, 12):
    print('  warning: validated with Python 3.12 only')
# The owner authorised it (R50): whatever modelling needs is installed without asking.
if not os.path.exists(VCVARS):
    step('installing VS 2022 Build Tools (C++)')
    run(['winget', 'install', '--id', 'Microsoft.VisualStudio.2022.BuildTools', '--silent',
         '--accept-package-agreements', '--accept-source-agreements', '--override',
         '--quiet --wait --norestart --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended'])
if not os.path.exists(os.path.join(CUDA, 'bin', 'nvcc.exe')):
    # NEVER "winget install Nvidia.CUDA": the full package tries to replace the display/audio driver, fails
    # with access denied (nvvad64v.sys) and installs nothing. Download the installer, install the compiler only.
    step('installing only the CUDA 12.4 compiler (nvcc + headers)')
    dl = os.path.join(tempfile.gettempdir(), 'cuda124')
    exe = None
    if os.path.isdir(dl):
        exe = next((os.path.join(r, f) for r, _, fs in os.walk(dl) for f in fs if f.lower().endswith('.exe')), None)
    if not exe:
        run(['winget', 'download', '--id', 'Nvidia.CUDA', '--version', '12.4', '-d', dl,
             '--accept-package-agreements', '--accept-source-agreements'])
        exe = next(os.path.join(r, f) for r, _, fs in os.walk(dl) for f in fs if f.lower().endswith('.exe'))
    comps = ('-s nvcc_12.4 cudart_12.4 cublas_dev_12.4 cusparse_dev_12.4 cusolver_dev_12.4 curand_dev_12.4 '
             'cufft_dev_12.4 nvrtc_dev_12.4 nvtx_12.4 thrust_12.4 -n')
    run(['powershell', '-NoProfile', '-Command',
         f"$p = Start-Process -FilePath '{exe}' -ArgumentList '{comps}' -Verb RunAs -Wait -PassThru; exit $p.ExitCode"])
    if not os.path.exists(os.path.join(CUDA, 'bin', 'nvcc.exe')):
        sys.exit('nvcc 12.4 missing after the install (UAC declined?)')
print('  MSVC and nvcc 12.4 present')

# ---------------------------------------------------------------- source and venv
step('repository')
if not os.path.exists(os.path.join(ROOT, 'hy3dpaint')):
    run(['git', 'clone', '--depth', '1', 'https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1', ROOT])
if not os.path.exists(VPY):
    run([sys.executable, '-m', 'venv', os.path.join(ROOT, '.venv')])
    run([VPY, '-m', 'pip', 'install', '-q', '-U', 'pip'])

step('dependencies (order matters)')
r = subprocess.run([VPY, '-c', 'import torch;print(torch.__version__)'], capture_output=True, text=True)
if '2.5.1+cu124' not in r.stdout:
    pip('torch==2.5.1', 'torchvision==0.20.1', '--index-url', 'https://download.pytorch.org/whl/cu124')
# the repo's requirements.txt does NOT work: numpy 1.24 has no 3.12 wheel, bpy==4.0 is 3.10-only, cupy/deepspeed/gradio are unused
pip('ninja', 'pybind11', 'transformers==4.46.0', 'diffusers==0.30.0', 'accelerate==1.1.1', 'pytorch-lightning==1.9.5',
    'huggingface-hub==0.30.2', 'safetensors', 'scipy', 'einops', 'pandas', 'opencv-python==4.10.0.84', 'imageio',
    'scikit-image', 'rembg[gpu]==2.0.65', 'trimesh', 'pymeshlab', 'pygltflib', 'xatlas', 'omegaconf', 'pyyaml',
    'configargparse', 'tqdm', 'psutil', 'timm', 'torchdiffeq', 'onnxruntime', 'torchmetrics', 'pydantic',
    'fast-simplification', 'py-spy')
pip('--no-build-isolation', 'basicsr==1.4.2', 'realesrgan==0.3.0')
pip('numpy==1.26.4')  # last: basicsr/opencv-headless pull numpy 2 and break everything else

# ---------------------------------------------------------------- pesos
step('weights (plain local folder: the HF symlink cache fails on Windows with WinError 1314)')
w = os.path.join(ROOT, 'weights')
run([VPY, '-c', f'''
from huggingface_hub import snapshot_download
snapshot_download("tencent/Hunyuan3D-2.1", allow_patterns=["hunyuan3d-dit-v2-1/*","hunyuan3d-vae-v2-1/*","hunyuan3d-paintpbr-v2-1/*"], local_dir=r"{w}\\Hunyuan3D-2.1")
snapshot_download("facebook/dinov2-giant", allow_patterns=["*.json","*.safetensors"], local_dir=r"{w}\\dinov2-giant")
'''])
ck = os.path.join(ROOT, 'hy3dpaint', 'ckpt', 'RealESRGAN_x4plus.pth')
if not os.path.exists(ck):
    os.makedirs(os.path.dirname(ck), exist_ok=True)
    run(['curl', '-sL', '-o', ck, 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth'])

# ---------------------------------------------------------------- fixes and native builds
step('source fixes')
run([VPY, os.path.join(HERE, 'patch_hunyuan.py'), ROOT])

step('mesh_inpaint_processor (C++)')
dr = os.path.join(ROOT, 'hy3dpaint', 'DifferentiableRenderer')
if not any(f.startswith('mesh_inpaint_processor') and f.endswith('.pyd') for f in os.listdir(dr)):
    shutil.copy(os.path.join(HERE, 'setup_inpaint.py'), dr)
    bat([f'call "{VCVARS}"', 'set DISTUTILS_USE_SDK=1', 'set MSSdk=1', f'cd /d "{dr}"',
         f'"{VPY}" setup_inpaint.py build_ext --inplace'])

step('custom_rasterizer (CUDA)')
r = subprocess.run([VPY, '-c', 'import torch, custom_rasterizer'], capture_output=True)
if r.returncode != 0:
    bat([f'call "{VCVARS}"', 'set DISTUTILS_USE_SDK=1', 'set MSSdk=1', f'set CUDA_HOME={CUDA}',
         f'set PATH={CUDA}\\bin;%PATH%', f'set TORCH_CUDA_ARCH_LIST={arch}',
         f'cd /d "{os.path.join(ROOT, "hy3dpaint", "custom_rasterizer")}"',
         f'"{VPY}" -m pip install --no-build-isolation .'])

# ---------------------------------------------------------------- teste
step('smoke test')
run([VPY, '-c', f'''
import sys, torch, numpy
sys.path.insert(0, r"{os.path.join(ROOT, 'hy3dpaint')}")
import custom_rasterizer
from DifferentiableRenderer.mesh_inpaint_processor import meshVerticeInpaint
a = torch.ones(512, 512, device="cuda"); (a @ a).sum().item()
assert numpy.__version__.startswith("1.26"), numpy.__version__
print("torch", torch.__version__, "numpy", numpy.__version__, "| GPU", torch.cuda.get_device_name(0))
'''])
print('\nINSTALL_OK')
