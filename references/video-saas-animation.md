# Video — SaaS animation (storyboard-first motion ads built as code)

> Imported from the `saas-animation v2` skill (2026-12-04, at the owner's request) and adapted to the
> Angatu standard. The original text lives in `references/saas-animation-original.md`; its deep
> references are next to it (`saas-style-rules.md`, `saas-engine-3d.md`, `saas-engine-2d-puppet.md`, `saas-blender.md`,
> `saas-into-footage.md`, `saas-sound-and-music.md`, `saas-pitfalls.md`). The tools live in
> `tools/video/saas-animation/` (`scripts/` and `templates/`).
>
> **This is the "video motion" engine for short, high-end SaaS, app, product and brand pieces**
> (≈ 8–60 s): real UI flying through one continuous 3D camera, shots that transform into each other,
> puppet-animated illustrations, Blender product shots. It runs inside R37: G5, the brief, the kept
> folder and the review loop all still apply. What changes is the engine (a canvas page rendered by
> `render.mjs`, not a Remotion project) and the approval artifact (a numbered storyboard).

---

## 1. When to pick it over Remotion

| Use saas-animation | Stay in Remotion (`video-motion.md`) |
|---|---|
| A product / SaaS / app / brand ad where the look is "UI in 3D space", morph transitions, one camera | A long narrated tutorial, a screen capture walked through word by word |
| The Angatu institutional piece ("por que um sistema personalizado") | A B1 PHONK edit, or a B2 asked to look like the earlier reels (`video-phonk*.md`) |
| **Every new-client edit, B2** (`video-phonk-continuous.md`, owner's rule of 2026-12-30) | — |
| A logo animation, a product launch, a 3D product shot | Anything that leans on `@remotion/*` packages already tested here |

When in doubt, ask in G5: *"Quer no estilo motion SaaS (câmera contínua, interface flutuando em 3D) ou no
estilo das nossas edições em Remotion?"*

## 2. The gate — storyboard first, every time

The original skill's iron rule is kept and made an Angatu gate (it is G5's "approved plan" for this engine):

1. **Brief and ingredients** (G5, `video-briefing.md`): product, audience, length, platform/aspect,
   narration source, and *"O vídeo leva a marca da Angatu Sistemas?"*. Search the machine first: the
   Angatu mark is `~/Videos/Angatu/_marca/angatu-sistemas.png` (and the lockups in
   `tools/proposal/assets/`), the tokens come from <https://angatusistemas.com.br> (`ds.css`: navy
   `rgb(5,29,56)`, sky blue, WhatsApp green; Bricolage Grotesque for display, Inter for text). Never draw
   a logo from memory.
2. **Decide the ending** backwards from the action: WhatsApp, the site, "peça seu orçamento".
3. **Numbered storyboard** — 5–10 shots, each with a time range, a frame made with real assets, the
   on-screen line, the voice line(s), what moves and how it becomes the next shot. Fill
   `templates/storyboard.html` (copied into the video's folder), render frames with
   `render.mjs stills`, screenshot the board and **show it to the user**. Publish it as a private artifact
   when that helps them look at it. Then **stop**.
   - Nothing is built, rendered, voiced or scored until the user clearly approves ("aprovado", "pode
     fazer", "sim"). Notes are not approval: update the board, show it again, wait again.
   - A note that changes shots, their order or a transition re-opens the board. Timing or styling
     notes do not.
4. **Build** — copy the template and scripts into the video's folder. Page contract: canvas `#c`,
   `window.renderAt(t)`, `window.TOTAL`, `window.ready`, `window.EVENTS`, `?t=` for a still, `?scale=2`
   for 4K. Every beat time sits in one block at the top (`const B = {...}`), so re-timing is one line.
   When there is narration, the beats come from the measured voice (section 4), not by hand.
5. **Review stills as a motion designer** — `node scripts/render.mjs stills page.html out/ 0.5 1.2 …
   --gpu`, then `python scripts/contact_sheet.py out/ sheet.jpg`, and look. Check every transition at
   3–4 points, not just the holds. This feeds `video-review.md` (R37 is done only when watched and heard).
6. **Render** — `node scripts/render.mjs video page.html out/video.mp4 --fps 30 --scale 1 --gpu`
   for review, `--scale 2` for the 4K/1080×1920@2 master. One or two renders at a time on this machine
   (GTX 1660).
7. **Sound after the picture is approved** (section 4).
8. **Notes rounds** — back up the page before each round, never delete the user's files, report in plain
   PT-BR what changed and what was actually checked (stills are not playback).

## 3. Style — what makes it look good

The full list with reasons is `saas-style-rules.md`; the short version, which R35
(`anti-ai-design.md`) agrees with:

- **Every shot transforms into the next** — no cross dissolves. The key shape of this shot grows,
  floods with the next background colour, and the next shot eases in (93 % → 100 %). An ~8 % squash of
  anticipation first.
- **Dead centre** for what matters; **something always moves** (a slow push is enough);
  **direction never reverses** (one continuous curve per move); **fast, then slow for longer**.
- **Text**: the brand font, short PT-BR lines, sentence case ending in a full stop, word by word from
  blurred to sharp with a small rise (0.06–0.09 s stagger). No bounces, no scale pops, no gradient text
  on colour fields. Readable size per `video-motion.md` section 6 (≥ 55 px on a 1080-wide frame).
- **Never an empty frame** — always a Pinterest photo, real UI or art on screen (section 7).
- **Real UI, cleaned** — screenshots of Angatu's real systems or faithful vector rebuilds with
  fictitious data (no real client data, R30/LGPD), no notification badges.
- **One light source, shallow depth of field** for 3D.
- **A clear call to action** — the WhatsApp pill, the URL typed in a search box with a caret.

## 4. Sound — Angatu overrides

The original skill suggests ElevenLabs, Suno and a synthesized kit. Here:

- **Effects** come only from the angatu-motion-sfx pack (R51); `scripts/synth_sfx.py` is not used on Angatu
  work. **Music** is the owner's file or the CC0 library in `~/Videos/Angatu/`; **voice** is asked in every
  video (`video-voice.md`); Mirli only when asked (R47). Everything passes the audio-analyzer, and music
  sits 8–10 dB under voice and effects ("bem baixinha" is the owner's standing preference).
- **Sync from the page, never by hand**: `node scripts/render.mjs events page.html events.json --gpu`,
  then `python scripts/mix.py cues.json sfx.wav --lib <folder> --events events.json` — cues name events
  (`"event": "card.open"`), so a re-timed animation re-times its sound. Whooshes only for movement; a
  morph gets a pop or a soft hit.
- **Voice** — when the owner names OpenRouter Gemini TTS, `tools/video/tts.py` (see `video-voice.md`),
  including the **two-person dialogue** mode (`tts.py dialogue`), which writes one take per line plus a
  `timeline.json` with each line's start and end; the page's beat block is filled from that file, so
  every shot cuts on a spoken line.
- Mux: `render.mjs video … --audio master.wav`, or ffmpeg `-map 0:v -map 1:a -c:v copy -c:a aac`.

## 5. Windows notes (this workstation)

- `python`, not `python3`. Node 24 and Chrome are installed; `render.mjs` finds
  `C:/Program Files/Google/Chrome/Application/chrome.exe` on its own; set `CHROME` if not.
- The full FFmpeg is in `~/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_*/…/bin` — export it to
  `PATH` in Git Bash before rendering.
- 3D pages need `--gpu` on every still and render (headless Chrome has no WebGL2 without it).
- The video folder is still `~/Videos/Angatu/<cliente>-<peca>/` with `docs/BRIEFING.md`,
  `docs/STORYBOARD.md` (the approved board, shot by shot), `docs/LICENCAS.md` and `docs/REVISAO.md`.

## 6. Keep it above board

Every claim on screen or in the voice is true and something Angatu can back up — no invented numbers,
clients, reviews or badges, no promise of results. Spec ads for brands Angatu does not work for end with
"Spec ad. Não afiliado a <marca>." and are never run as paid ads.

## 7. Lessons from the first Angatu piece (`angatu-app-proprio`, 2026-12-05)

- **Portrait 3D needs distance, and the camera only moves forward.** A landscape object (a real monitor) or a phone with a
  title above and a caption below needs ~2000–2900 world units of distance at fov 38. Lay the world out so each next
  subject is *further down the path* (more negative z) and the camera never backs off to reframe; plan the z of every
  shot on paper before keying the camera.
- **The camera curve must be monotone.** A plain non-uniform Catmull-Rom/Hermite overshoots when one segment is much
  faster than its neighbours (a fly between stations): the camera looked at the sky and the frame went black. Use
  monotone tangents (harmonic mean of the neighbouring slopes, 0 when they change sign). Objects that hold still between
  moves are placed piecewise, never through the same spline.
- **"Literal" objects are literal.** A monitor is landscape, with bezel, chin, thickness slices, back cover, neck and
  base, showing a real IDE (file tree, tabs, code, minimap, status bar); a vertical screen was rejected by the owner.
- **Angatu-themed transitions** come from the mark: the three circuit traces with round nodes (on the floor from the
  logo, from the monitor to the phone at `app.publicar()`, as a diagonal wipe across the frame on each fly), and the
  shield silhouette as a mask that opens onto the end card. Text drawn in 2D over the 3D (traces, wipes, captions)
  uses `S3.project()` to stay locked to world points.
- **Captions the owner liked**: a phone-keyboard message field, typed letter by letter (each letter pops in), caret
  blinking, the speaker's colour (pink = her, blue = him), typing done at 75 % of the line, a soft tap per letter
  mixed around −31 dB.
- **Real images come from Pinterest, always** (owner's rule, 2026-12-05, replaces the old Pexels default): every
  photo that shows the real world (vehicles, drivers, cities, roads, people at work) is searched on
  `pinterest.com/search/pins/?q=<termo>` in the browser pane and saved from `i.pinimg.com/originals/…` (or the
  `736x/` size when there is no original) into `assets-src/pinterest/`, with the pin URL of each file recorded in
  `docs/LICENCAS.md`. Check every photo for licence plates, faces in close-up and personal data before using it
  (blur or crop what identifies someone), and never a photo with another brand's logo as the subject. Brand
  icons (WhatsApp) come from Simple Icons.
- **No frame is ever empty** (owner's rule, 2026-12-05): at every instant of the video — and on every storyboard
  frame — something illustrative is on screen: a Pinterest photo, a real UI, a 3D object, a map, an illustration.
  A plain colour field with only a line of text, a blank background between shots, or a "placeholder" frame is a
  defect. Morph transitions flood into the next shot's *image*, not into a bare colour; the end card carries art
  behind the logo. Checked on the contact sheet: any still that is only background + text fails review.
- **Mirli**: Stable Audio 3 SFX takes 10–30 s per request once warm (the first can take ~3 min); ACE-Step returns ~27 s
  for a 34 s request and its `extend` can time out over MCP — line a section boundary up with the visual drop by
  offsetting the track and extend the tail with an `acrossfade` repeat of the last section.
- **mix.py keys events by name**, so repeated events (keys, letters, pops) are expanded into `at` cues from
  `events.json` by a small script (`scripts/cues.py` in that project). Python with numpy/scipy is `py -3.12` here.
- Final loudness for Reels: −14 LUFS integrated, −1.5 dBTP, music ducked under the voice with `sidechaincompress`.

---
*Original source: the `saas-animation v2` skill, adapted to the Angatu standard · written and audited by Angatu Sistemas*
