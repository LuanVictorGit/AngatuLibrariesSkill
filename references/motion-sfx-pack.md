# Motion video sound effects — the angatu-motion-sfx pack (R51)

> Covers R51. Every sound **effect** in an Angatu motion video (R37, the saas-animation engine, R48 cartoon,
> any reel or ad) comes from the owner's pack **angatu-motion-sfx**. It replaces Mirli for effects in
> motion videos; music and voice still follow R47 (`audio-mirli.md`) and `video-voice.md`, and every
> effect is still measured by the audio-analyzer MCP.

## 1. Where the pack lives — import it if it is missing

- Local folder: `~/tools/angatu-motion-sfx/sfx/` (65 files) with `catalogo.md` (role of each sound, measured).
- Repository: <https://github.com/LuanVictorGit/angatu-motion-sfx> — **private**.
- Before the first cue of a motion video, check the folder. Missing or incomplete → import it, without asking:

  ```bash
  gh repo clone LuanVictorGit/angatu-motion-sfx ~/tools/angatu-motion-sfx   # first time
  git -C ~/tools/angatu-motion-sfx pull                                    # already there
  ```

  The clone uses the owner's `gh` login. If it fails (no access, no network), the video is not done:
  say so, do not fall back to Mirli or to synthesised effects in silence.

## 2. The repository stays private

Most files are Epidemic Sound (`ES_*`), Pixabay and a premium pack. Their licences allow them inside the
owner's videos but **forbid redistributing the files**. So: never make the repository public, never copy
the files into a public repository (a project repo that is public, this skill's repo, a public artifact),
and in a project keep them out of git when the project repo is public — the mixed stem and the MP4 are fine.
Collaborators are added on the private repository by the owner's request only.

## 3. How to use it

1. Read `catalogo.md` and give every event family one role (key, pop, open, glint, confirm, whoosh, riser, impact).
2. Point the mixer at the pack: `python mix.py cues.json sfx.wav --lib ~/tools/angatu-motion-sfx/sfx --events events.json`.
   `"file"` is the **exact file name** (several names contain each other, e.g. `click.mp3` in
   `CRISPY CLICK.mp3`; the project's `mix.py` prefers an exact name match).
3. Files with several hits or a long tail (`ES_*` confirm/notification tones, swipes, chimes) get `"dur"` so only
   the first hit plays; risers and impacts with a late peak use `"align": "peak"`.
4. Copy the files the video uses into the project's `audio/sfx/` (or `public/sfx/`) so it rebuilds on its own,
   and list each in `docs/LICENCAS.md` with origin "angatu-motion-sfx (licença do pacote do dono)".
5. Measure: every cue lands on its event (`mix.py` sync report), the effect stem in the audio-analyzer
   (no clipping, no dead gaps, centre and flatness reasonable), and a per-hit check that repeated sounds
   (letters, keys) all sound — no silent or noise-only slice.
6. A role the pack cannot fill (a sound that really does not exist in it) is a question to the owner: say
   which and why. Mirli or any other source only when he asks for it.

## 3a. Every visual effect has its sound (owner's rule, 2026-12-05)

List every visual event of the page (`window.EVENTS`, one entry per occurrence — repeated names are expanded into
`"at"` cues, since `mix.py` keys `"event"` by name) and give each one a sound from the pack: a pin dropping, a card or
chip popping in, an iris or wipe, a trace zapping, a counter typing, a check, a strike-through, a logo landing, a
CTA. Each cue starts on the frame the change first becomes visible (or `align: peak` on the landing frame for
risers and impacts). Review fails on a visual event with no sound, a sound with no visual event, or a cue more
than one frame (33 ms) off. Mirli is not used for effects unless the owner asks for it.

## 4. A cut from a file — check it is a hit

When a single hit is cut out of a longer file, cut at the measured onset (a few ms before the attack),
never at a fixed time, and measure every slice: a slice that is silence or noise becomes a loud random click
once the mixer normalises it (the 2026-12-05 iPhone keyboard bug).
