# 3D modelling from an image — Hunyuan3D 2.1, Instant Meshes, Blender (R50)

> Covers R50. Any request to turn an image (character, mascot, product, prop) into a 3D model —
> GLB/FBX, textured, optionally rigged and animated, shown in a web viewer — runs this pipeline.
> Every item in section 6 is a failure that already happened once and cost hours; read it before
> starting, not after something breaks.

---

## 1. Autonomy — install what is missing, without asking

Who talks to the owner and who builds: `video-production.md`, section 2.

The owner authorised it (2026-11-30): **if a tool the modelling needs is missing, the agent installs
it on its own** — Python packages, the Hunyuan3D repository and weights, VS 2022 Build Tools, the CUDA
compiler, Instant Meshes, Blender, Blender add-ons. No question first, no "document it for later".
`tools/modeling3d/hunyuan/install_hunyuan3d.py` does all of it (one UAC prompt for the CUDA compiler).

Still true: downloads come only from the official source (GitHub release of the project, Hugging Face
`tencent/…` / `facebook/…`, winget, blender.org); the machine is never rebooted without asking; the
user's own files are never deleted (R46 covers only what the agent made).

**Hunyuan3D 2.1 is the engine.** TripoSR is retired — if `~/tools/TripoSR` or
`~/.cache/huggingface/hub/models--stabilityai--TripoSR` exist, say so and delete them only with the
owner's yes (R46: what was already there is never removed unasked). Mixamo and AccuRIG
need the user's own accounts (Adobe, Reallusion): the agent does not log in; it rigs in Blender and
always delivers `modelo_sem_rig_para_mixamo.fbx` so the user can upload it there if they want.

## 2. Where things live on this workstation

| What | Where |
|---|---|
| Hunyuan3D 2.1 (Shape + Paint), venv, weights | `~/tools/Hunyuan3D-2.1` (`.venv`, `weights/`) — override with `HY3D_ROOT` |
| Instant Meshes | `~/tools/instant-meshes/Instant Meshes.exe` (downloaded by the pipeline if missing) |
| Blender | `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` — override with `BLENDER_EXE` |
| Global Python | `%LOCALAPPDATA%\Programs\Python\Python312\python.exe` — **by full path** (section 6.1) |
| The pipeline | `tools/modeling3d/` in this skill |
| GPU | GTX 1660 Super, **6 GB**, Turing (compute 7.5), PCIe 3 |

## 3. The pipeline — one command

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" `
  "$HOME\.claude\skills\AngatuLibrariesSkill\tools\modeling3d\hunyuan\install_hunyuan3d.py"
```

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" `
  "$HOME\.claude\skills\AngatuLibrariesSkill\tools\modeling3d\run_pipeline.py" `
  "<image>" "<out_dir>" --title "Nome do personagem"
```

The installer is idempotent (ends in `INSTALL_OK`); run it first in every session that models. The
pipeline is resumable: each step is skipped when its output exists, so after a failure fix the cause
and run the same command again. `--no-rig` for props and objects.

| Step | Output | Tool | Time on the 1660 |
|---|---|---|---|
| 1 | `shape.glb`, `shape_rgba.png` | Hunyuan3D Shape 2.1, fp32, per-block offload | ~35 min (diffusion ~17, volume decode ~15) |
| 2 | `paint/model.obj` + albedo/metallic/roughness | Hunyuan3D-Paint 2.1, fp32, 6 views | ~22 min (~72 s per step × 15) |
| 3 | `work/high.blend` (textures packed) | Blender `01_prep_high.py` | < 1 min |
| 4 | `work/low.obj` (~17.6k quads at `--faces 4500`) | Instant Meshes | seconds |
| 5 | `final/modelo_animado.glb/.fbx`, `modelo.blend`, `texturas/`, unrigged FBX | Blender `02_final.py` | < 1 min |
| 6 | `<image>_3d.html` | `04_viewer.py` | seconds |

Long steps run in the background with their log in `<out_dir>/logs/`; wait on the log file, never on a
`grep | tail` pipe (it buffers and shows nothing until the end).

Timing is the budget. A Paint step much slower than ~72 s, or a Shape step much slower than ~20 s,
means something in section 6.3 regressed — stop and diagnose instead of waiting hours.

## 4. What the outputs are

- **GLB** (the main deliverable; ".ogl"/".gltf" in a request means this): mesh, 2048 albedo, normal
  map baked from the high mesh, ORM map (G roughness, B metallic), skeleton of 22 bones, clips
  `Parado`, `Acenar`, `Andar`, `Pular`.
- **FBX** of the same, plus an **unrigged FBX** for Mixamo / AccuRIG.
- **`modelo.blend`** with everything, for edits.
- **Viewer HTML**: self-contained (GLB in base64, three.js from unpkg), studio light with soft shadows,
  orbit, Textura / Argila / Malha, a button per clip, auto-rotate. `window.modelo3d` exposes
  `{mixer, actions, play, controls}` so a clip can be paused at an exact time for checking.

## 5. Done means looked at

1. The **albedo atlas** (`paint/model.jpg`) is opened as an image: skin, eyes, clothes and shoes are
   recognisable. Magenta anywhere = a texture path broke (6.4).
2. The **viewer** is served over HTTP (the browser pane refuses `file://`: use a `python -m http.server`
   preview) and looked at in Textura and Argila, front and back.
3. **Every clip** is checked frozen at its key time through `window.modelo3d` — Acenar at ~0.9 s, Pular
   at ~0.63 s, Andar at ~0.27 s — not just "the button plays something".
4. No console errors. Test outputs deleted (R46).

---

## 6. Do / don't — every trap already hit

### 6.1 Shell and paths (Windows)

- **Don't** call `python` in Git Bash: it is the Microsoft Store alias ("Python was not found").
  **Do** use the full path of Python 3.12 or the venv's `python.exe`.
- **Don't** pass a `.bat` path with a space to `cmd /c` from Bash: it breaks on `C:\Users\Luan Victor`.
  **Do** put the `.bat` in `%TEMP%` (no space) — the installer does.
- **Don't** give Instant Meshes a path with a space ("Unable to open OBJ file"). **Do** run it inside
  the folder with relative names — the pipeline does.
- **Don't** pass relative paths to Blender scripts: images get saved relative to Blender's own
  folder. **Do** use absolute paths (`cygpath -m "$PWD/..."` in Bash).
- **Don't** expand `$HOME` unquoted in Bash (`mkdir -p $HOME/...` splits at the space). Quote it.

### 6.2 Installing Hunyuan3D 2.1

- **Don't** `pip install -r requirements.txt`: numpy 1.24 has no 3.12 wheel, `bpy==4.0` is 3.10-only,
  cupy/deepspeed/gradio are dead weight. **Do** use the installer's pinned list (torch 2.5.1 cu124,
  transformers 4.46.0, diffusers 0.30.0, huggingface-hub 0.30.2 …).
- **Don't** let numpy float: `basicsr`/`opencv-python-headless` pull numpy 2 and everything breaks.
  **Do** pin `numpy==1.26.4` **last**. Install `basicsr`/`realesrgan` with `--no-build-isolation`.
  `fast-simplification` is a hidden dependency of the Paint remesh — install it.
- **Don't** download weights into the HF cache: on Windows the symlinks fail (`WinError 1314`).
  **Do** `snapshot_download(..., local_dir=weights/...)` and point `HY3DGEN_MODELS` there.
- **Don't** `winget install Nvidia.CUDA`: it tries to replace the display/audio driver, fails with
  access denied on `nvvad64v.sys` and installs nothing. **Do** `winget download` the 12.4 installer and
  run it with `-s nvcc_12.4 cudart_12.4 cublas_dev_12.4 … -n` (compiler and headers only).
- **Don't** expect the native modules to build as shipped. MSVC rejects the narrowing in
  `torch::zeros({size_t})` (C2398) and Windows `long` is 32-bit (`data_ptr<long>` → LNK2001).
  **Do** run `patch_hunyuan.py` (idempotent; also fixes the trimesh `face_count`, the meta-device
  `Generator` and the reference image device) before building.
- **Do** build inside `vcvars64.bat` with `DISTUTILS_USE_SDK=1` and `MSSdk=1` (otherwise setuptools
  says "Unable to find a compatible Visual Studio installation") and `TORCH_CUDA_ARCH_LIST` set to the
  GPU's compute capability.

### 6.3 Running on a 6 GB Turing GPU

- **Don't** run in fp16 on a GTX 16-series: measured 0.5 TFLOPs fp16 vs 4 TFLOPs fp32 — fp16 is 8×
  slower here. **Do** load both models in fp32 and offload weights to pinned RAM.
- **Don't** trust `.eval()` to be called: Shape 2.1 came out in training mode and took the slow MoE
  path. **Do** call `.eval()` on model, VAE and conditioner.
- **Know the silent killer: Windows spills VRAM into shared system RAM instead of raising OOM.**
  Symptom: GPU at 100 %, ~5.8 GB used, one step taking 5–10 minutes. Confirm with
  `(Get-Counter "\GPU Process Memory(*)\Shared Usage").CounterSamples` — gigabytes of shared usage on the
  python process. Every fix below exists to stay under ~5 GB of dedicated memory:
  - Shape: DiT blocks offloaded one by one; VAE in RAM during diffusion; image encoder off the GPU
    after use.
  - Paint: **never** `_exclude_from_cpu_offload = ['unet']` — diffusers then moves the whole UNet to
    the GPU. Install model offload first, remove the UNet's accelerate hook, then per-layer offload.
  - Paint: removing the UNet hook breaks diffusers' offload chain, so text/image encoder and VAE stay
    on the GPU (≈1.6 GB) — move them to CPU in a UNet pre-forward hook.
  - Paint: its CFG is **triple** (batch 3 × 2 materials × views). Split it into three batch-1 calls —
    same maths, a third of the activations; clear `dino_hidden_states_proj` from the shared cache
    between calls.
  - Paint: the CUDA allocator cache swelled to 15 GB reserved for 4 GB allocated (weights going in
    and out fragment it). `torch.cuda.empty_cache()` whenever reserved − allocated > 0.8 GB.
  - Paint: DINOv2-giant only on the GPU while it runs, its output moved to CUDA; chunked feed-forward;
    memory-efficient SDPA forced.
- **Don't** cut views to save memory before checking the above: 4 views was as slow as 6 because the
  real cause was elsewhere. Measure first (a `torch.cuda.memory._record_memory_history` snapshot showed
  the batch and the bloat in one run).
- **Don't** run CPU-heavy work (Blender Cycles renders, bakes) while Paint runs: it went from 379 to
  527 s per step. Prepare scripts, don't render, until the GPU step ends.

### 6.4 Processes

- **Don't** `taskkill /IM python.exe`: it also kills the preview server (`python -m http.server`) and
  other Python services, and a force-killed CUDA process once left `cublasLt64_12.dll` corrupt in
  Windows' image cache — every later `import torch` failed with `WinError 1114`, file hash intact.
  **Do** kill by PID. If 1114 appears anyway: copy the DLL over itself (new file, new section) — the
  pipeline does this automatically.
- **Don't** poll a long job by sleeping in a loop on a piped command. Log to a file, wait on the file
  or a background task.

### 6.5 Blender

- **Don't** look for loose islands on the Paint OBJ as imported: it is split along every UV seam
  (633 "islands"), and the cleanup deleted real geometry. **Do** weld (`remove_doubles 1e-5`) first —
  UVs are per corner, nothing is lost.
- **Don't** save the high mesh's `.blend` with linked textures: relative paths break when saved in
  another folder and the bake comes out **magenta**. **Do** `bpy.ops.file.pack_all()` before saving.
- **Don't** assume a new material has a node called "Principled BSDF" in Blender 5: look it up by
  type (`BSDF_PRINCIPLED`), create it when absent.
- Instant Meshes `-p 4` (pure quads) multiplies the target: `-f 4500` gives ~17.6k quads, `-f 16000`
  gave 63k.
- Bake on CPU while the GPU is idle or busy alike: `selected_to_active`, extrusion 0.012, ray 0.04,
  margin 12. Roughness and metallic are baked through an Emission swap, then packed into ORM.

### 6.6 Rig and animation

- Hunyuan characters come with **arms fused to the torso** (one surface). Raising an arm drags the
  torso side along as a membrane ("asa"). Measured choices:
  - **Do** clean automatic weights by 3D distance to the arm bones (keep inside 0.062 m, fade to
    0.088 m, scaled to a 1.40 m character): torso stays put for arms near the body.
  - **Don't** cut the mesh between arm and torso: tried, it leaves jagged visible slits even at idle.
  - **Do** keep arms within ~45° of the body. The wave opens the upper arm ~45° and raises the
    forearm; the jump swings arms ±35°. Overhead poses are not delivered on a fused mesh.
- Bones are placed from mesh measurements (`rigkit.measure`), posed by world-space directions
  (`aim`), keyed as quaternions, one action per clip on muted NLA tracks, exported with
  `export_animation_mode='ACTIONS'`.
- Character's right is −X (it faces −Y); Blender's `.R` side.

### 6.7 Viewer

- The browser pane refuses `file://` — serve the folder (a `preview_start` config with
  `python -m http.server`).
- Frame the model from the camera FOV and aspect (`fit()`), so narrow screens show the whole body
  under the header.
- Don't decide a clip is wrong from a screenshot taken mid-crossfade: freeze it with
  `window.modelo3d` at a known time.

## 7. Adapting

- **Different subject** (animal, product): `--no-rig`, or write new measurements and clips in
  `rigkit.py` — the humanoid rig assumes a standing biped in A/I pose, arms down.
- **Bigger GPU** (≥ 12 GB): the same scripts work; the offload just costs a little time. fp16 is fine on
  RTX cards (tensor cores) — measure before switching.
- **Quality knobs**: `--views 6` (up to 9), Paint `--tex` is saved at half (`--tex 2048` in the
  pipeline asks Paint for 4096 and keeps 2048), Shape `--octree 384`, `--steps 50`.
