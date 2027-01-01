# Motion video tools — kept current, and recorded here (R52)

> Covers R52 (owner's rule, 2026-12-25). Applies to every video job: the Remotion module
> (`video-production.md`), the saas-animation engine, the R48 cartoon pipeline and the landing hero
> (`landing-motion.md`).

---

## 1. When

- Before the first scene of any video work, new or revision.
- Whenever the owner asks to update the video tools.

Only the tools the job actually uses are checked: a video without cartoon shots does not touch Blender,
and Mirli is touched only when the owner asked for Mirli (R47).

---

## 2. The cycle

1. **Read the installed version** (table in section 3).
2. **Read the newest stable one** from the package registry or the repository tags, at that moment,
   never from memory or from the ledger below. Pre-releases (`alpha`, `beta`, `rc`) do not count. Where
   the agent hierarchy sends web reading to a researcher, it goes there.
3. **Before a major version jump, read the release notes** and list what breaks for this job.
4. **Update**, without asking, what is already installed.
5. **Prove it** with the check of the table. A tool that was updated and not proven is not used.
6. **Record and publish** (section 5).

**Still needs the owner's yes:** a tool that is not installed and that no rule already authorises, a paid
plan, a new licence or new licence terms, a new **Blender feature release** (5.2 → 5.3) or a new **Node
major**. The last two replace a platform that other pipelines were tested on (R50, the existing video
folders), so they are installed side by side or not at all.

**A broken update** is fixed forward first. Remotion is never downgraded (`video-production.md` 7a). Any
other tool with no fix available goes back to the previous version, and the pin is recorded in section 4
with its reason and the date.

---

## 3. Tools, checks and commands

| Tool | Installed | Newest | Update | Proof |
|---|---|---|---|---|
| Remotion and `@remotion/*` | `node -p "require('remotion/package.json').version"` in the video folder | `npm view remotion version` | new video: `create-video@latest`; existing folder: `npx remotion upgrade`, then every `@remotion/*` at the same exact version | `check-determinism` and one `still` |
| Official Remotion skills | `.claude/skills` of the video folder | follow the Remotion version | `npx remotion skills add` after every upgrade | the skill files are there |
| three.js (saas-animation, real 3D) | the version pinned in the page or `package.json` | `npm view three version` | new project pins the newest; an existing one moves only after the notes are read (examples and passes get removed between releases) | the page renders the same stills |
| FFmpeg (full build) | `ffmpeg -version` | `winget list --id Gyan.FFmpeg --upgrade-available` | `winget upgrade --id Gyan.FFmpeg` | `ffmpeg -hide_banner -filters` lists `blackdetect`, `freezedetect`, `ebur128`, `tile` |
| Python libraries (librosa, faster-whisper, pillow, scipy, numpy, opencv-python) | `python -m pip list` | `python -m pip list --outdated` | `python -m pip install -U <lib> "numpy==<installed>"`, with `--dry-run` first | `python -c "import librosa, faster_whisper, PIL"` |
| Blender (R48) | `blender.exe --version` | <https://download.blender.org/release/> | patch release of the installed line | `blender-core/scripts/env_report.py` |
| blender-skills (R48) | `git -C ~/tools/blender-skills describe --tags` | `git ls-remote --tags https://github.com/EL4CTEO/blender-skills` | `git -C ~/tools/blender-skills pull --ff-only`, then the `install.ps1` line of `video-cartoon-blender.md` | `env_report.py` runs |
| angatu-motion-sfx (R51) | `git -C ~/tools/angatu-motion-sfx log -1` | `git -C ~/tools/angatu-motion-sfx fetch` | `git -C ~/tools/angatu-motion-sfx pull --ff-only` | `sfx/catalogo.md` matches the folder |
| Mirli (only when asked, R47) | `git -C ~/tools/mirli describe --tags` | `git ls-remote --tags https://github.com/mirli-ai/soundbox` | fetch the tags, check out the newest, then the install and build lines of `audio-mirli.md` | the server answers and the models are listed |
| Node.js | `node -v` | <https://nodejs.org/dist/index.json> | patch and minor of the installed major | the video folder's render check |

---

## 4. Traps and pins

- **numpy sets the ceiling of the Python stack.** On Python 3.12 with numpy 1.26, `opencv-python` stops at
  **4.11.0.86**, `librosa` at **0.11.0** and `scipy` stays where it is; newer releases pull numpy 2, which
  other tools on the machine do not accept. That is why the update command always repeats the installed
  numpy.
- **Check which interpreter has the libraries** before updating or running a `.py` of `tools/video/`. With
  two Pythons installed, plain `python` may be the newest one, which has none of them: use the launcher
  (`py -3.12`) for both.
- **Remotion 4.0.528 to 4.0.551**, for a folder that is upgraded across them: `durationInFrames` now
  applies before `playbackRate` (4.0.530); VP8, VP9 and AV1 renders need `videoBitrate` when
  `encodingBufferSize` is set (4.0.531); the CLI rejects `--quality` (4.0.548) and no longer accepts
  implicit `--no-*` flags (4.0.549).
- **Remotion licence:** the project announces that the terms change in 5.0. Read
  `LICENSE.md` and ask the owner before the first upgrade to 5.x.
- **blender-skills 2.x** is a new major over the 1.3.3 the cartoon module was written against: read its
  README before updating, and fix `video-cartoon-blender.md` in the same commit if a command or a skill
  name changed.

---

## 5. Record and publish

Anything that changed (a version, a renamed API, a new command, a moved repository, a pin) is written in
section 6 and in the module it affects, and then, **without asking**:

```bash
cd ~/.claude/skills/AngatuLibrariesSkill
git pull --ff-only origin main
bash tools/validate-skill.sh                 # no failure that was not there before
git add <only the files this update touched>
git commit -m "chore(video): atualiza <ferramenta> para <versão>"
git push origin main
```

- The skill repository publishes from `main`: that is what every session syncs (R1).
- The message is in Portuguese and follows R31.
- Another person's uncommitted work is never staged, stashed or discarded. A diverged history or a
  missing push permission stops the publication: report it, keep the commit local.
- Nothing changed → no commit.

---

## 6. Ledger

Snapshot and history, newest first. It says what was seen on a date; section 2 still reads the newest
version at the moment of use.

### 2027-01-01 — a project's landing videos rendered again

Remotion moved from 4.0.551 to 4.0.553 (every `@remotion/*` package together) in the folder that renders the
videos of a product's landing page; the render of all compositions passed with no code change for the new
version. The same job added a half-size rendition (`scale: 0.5`) for a video shown much narrower than it was
recorded, because the browser shrinking the large file on a 1x screen blurred its text.

### 2026-12-25 — first survey (workstation of the owner; nothing updated yet)

| Tool | Installed | Newest stable | Pending at the next video job |
|---|---|---|---|
| Remotion | 4.0.545 to 4.0.549 in the existing folders | 4.0.551 | upgrade the folder being revised |
| three.js | pinned per project | 0.188.0 | pin in new projects |
| FFmpeg | 9.1 (winget package; was not on the agent shell's `PATH`) | 9.1 | keep; locate the binary under the WinGet packages folder when `ffmpeg` is not found |
| librosa / faster-whisper / scipy / numpy (3.12) | 0.11.0 / 1.2.1 / 1.17.1 / 1.26.4 | 0.11.0 is the newest for numpy 1.26; faster-whisper 1.2.1 | keep |
| pillow (3.12) | 12.3.0 | 13.0.0 | update |
| Blender | 5.2.1 LTS | 5.2.6 LTS; 5.3.1 feature release | 5.2.6 (patch); 5.3 needs the owner's yes |
| blender-skills | 1.3.3 | 2.1.2 (targets 5.2 LTS and 5.3) | read the README, then update |
| Mirli | 0.6.2 | 0.11.0 | only when Mirli is asked for; the repository moved to `mirli-ai/soundbox` |
| Node.js | 24.18.0 (maintenance LTS) | 26.15.1 LTS; 24.24.0 on the same major | 24.x update; 26 needs the owner's yes |
