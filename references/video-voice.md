# Video voice — which voice, and how it is generated

> Covers the generated half of the narration in R37. The briefing asks whether a video has narration
> and where it comes from (`video-briefing.md`, section 3a); this file is what happens when the answer is
> **"gerar a voz do zero"**. A recorded file the user sends skips straight to `video-audio.md`, section 3.

**There is no default voice: the owner is asked in every video** (owner's rule, 2026-12-30). No take is
generated before the answer, and a choice made for one video is not carried to the next. This is the only
place that lists the options; every other file points here.

---

## 1. The options offered

| Option | How it is generated | Notes |
|---|---|---|
| **Laura** (ElevenLabs v3) | OpenRouter, model `elevenlabs/eleven-v3`, voice `Laura` | Approved 2026-11-15 for an energetic ad. Write the energy and accent tags in the text (`[Brazilian Portuguese accent][energetic][fast-paced]`); without the accent tag it drifts to the Portuguese of Portugal |
| **Laomedeia** and **Puck** (Gemini) | OpenRouter, model `google/gemini-3.8-flash-tts` | Approved 2026-12-05. Laomedeia alone for a single narrator, both for a conversation (section 5). Always with a direction (`--style`) |
| **Mirli** | Local, `audio-mirli.md` and `video-audio.md` section 3 | Choosing it here is the owner asking for Mirli by name (R47) |

A voice outside this table is used when the owner names it. No local TTS model other than Mirli is tried:
the ones tested were rejected as robotic. Every take, whatever its source, passes the audio-analyzer
checks of `audio-mirli.md` section 5 before it is placed.

The two OpenRouter options cost money per take: say the price read on the model page when offering them.

### Why OpenRouter is allowed outside AngatuCRM (R26)

R26 sends AI through AngatuCRM so that no provider, key or bill sits inside an Angatu project, and
AngatuCRM does not generate audio. Video narration is a production step on this workstation, not a
feature of any application, so the owner allowed this one exception, for it only: `tools/tts.py` calls
OpenRouter from the video folder with the owner's key, kept in `~/.angatu/openrouter.key` — never in a
project, a repository, a Dockerfile or a client's server. A feature that speaks to end users still goes
through AngatuCRM.

---

## 2. The key — asked once, kept for every later video

1. Before the first take, `tools/tts.py` looks for `OPENROUTER_API_KEY` and then
   `~/.angatu/openrouter.key`. If neither exists, **ask the user for the key**:
   *"Me passa a sua chave da API do OpenRouter (começa com sk-or-). Ela fica guardada só neste
   computador, em `~/.angatu/openrouter.key`, e é usada toda vez que a voz for gerada."*
   Better still, the user saves it without pasting it in the chat, typing it hidden in their terminal:
   `python tools/tts.py key`.
2. When the user pastes it in the chat, save it with `tools/tts.py key` reading it from stdin, and never
   repeat it in a reply, a project file, a commit or a log.
3. The file is readable by this Windows user only (`icacls`). From then on every video reuses it without
   asking. A 401 means the key was revoked: ask for a new one and save it the same way. A 402 means no
   credits: tell the user, do not retry.

---

## 3. Generating

```bash
python tools/tts.py speak docs/narracao.txt public/voice/narracao.wav \
  --model google/gemini-3.8-flash-tts --voice Laomedeia --style "upbeat, confident, fast-paced radio ad"
```

`--model` and `--voice` are required: they are the owner's answer for this video. The tool asks for
`wav`; if the provider answers 400 for the format, pass `--format mp3`.

`docs/narracao.txt` is the spoken text of the **approved** script (`docs/ROTEIRO.md`), plain, one
paragraph per blank-line block. Each paragraph is one take (a long text does not drift), the takes are
joined with 350 ms of silence by FFmpeg, and one WAV is written. Then the narration follows the same path
as a recorded one: `tools/transcribe.py` measures every word (`video-audio.md`, section 3) and the plan
cuts on those words.

- **Spelled for the ear**: numbers, prices, acronyms and the client's name written as they should be
  said ("R$ 49,90" → "quarenta e nove reais e noventa centavos"; "CRM" → "cê erre eme"). The screen keeps
  the written form.
- **The user hears it at the first draft**, with specific questions ("a pronúncia de <nome> ficou
  certa?", "o ritmo do segundo parágrafo está bom?"). A word that comes out wrong is respelled in the
  text and only that paragraph is generated again — each generation costs, so never the whole script
  for one word.
- **Keep the direction a short English tag**: a long direction in Portuguese was read aloud at the start
  of every take. Transcribe the first take before generating the rest.
- **Never speed a take up afterwards** (`atempo`): ask for an agile pace in the direction, or cut words.
- `docs/LICENCAS.md` gets one line with the file, the model and voice used, and "uso comercial conforme
  os termos do OpenRouter e do provedor do modelo".

---

## 4. Status of this module

The OpenRouter path has produced narration for real videos with both models of section 1. Record here the
time and cost per minute of narration as they are measured.

---

## 5. Two people talking — the dialogue mode (owner's request, 2026-12-04)

When the owner asks for a conversation instead of a single narrator, the same OpenRouter exception
applies with these differences:

- Model **`google/gemini-3.8-flash-tts`**, unless the owner names another.
- Two voices, one per speaker, confirmed in the briefing and recorded in `docs/BRIEFING.md`. The pair the
  owner approved after a rejected first take: **Laomedeia** (upbeat, female) and **Puck** (upbeat, male).
- **Always pass a direction** with `--style`, as a short English tag
  (`--style A="upbeat, confident, fast-paced radio ad"`). Without it the delivery was flat and the owner
  called it "muito ruim".
- Script `docs/dialogo.txt`, one turn per line, `A: texto` / `B: texto`, spelled for the ear (section 3).
- `python tools/tts.py dialogue docs/dialogo.txt audio/dialogo.wav --voice A=Laomedeia --voice B=Puck`
  writes one take per line (`audio/dialogo_takes/`), the joined WAV and `dialogo.timeline.json` (each
  line's start and end). Re-running generates only the lines whose take was deleted — fix one word by
  deleting that take, never the whole script.
- The picture cuts on the timeline: every shot of the storyboard starts on a line's `start`.

---

*Original source: the OpenRouter documentation and Angatu Sistemas' own video practice · written and audited by Angatu Sistemas*
