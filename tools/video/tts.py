#!/usr/bin/env python3
"""
Generated narration for Angatu videos, through OpenRouter.

There is no default voice: the owner is asked in every video, and the answer is passed
as --model and --voice. See references/video-voice.md.

Commands:

  key    Saves the user's OpenRouter API key to KEY_FILE so every later video
         reuses it. Typed hidden in a terminal, or piped on stdin. The key never
         goes into a project, a repository, a reply or a log.

  speak  Reads the narration text file (one paragraph per blank-line block),
         generates one take per paragraph, joins them with 350 ms of silence and
         writes one WAV.

  dialogue  Two (or more) people talking. The script has one line per turn,
         "A: texto" / "B: texto"; each speaker letter maps to a voice with
         --voice A=Laomedeia --voice B=Puck. One take per line (kept in
         <out>_takes/), joined with --gap seconds of silence, plus
         <out>.timeline.json with every line's speaker, text, start and end --
         the page's beat block is filled from it. Only when the owner asks for
         a dialogue (video-voice.md, section 5). --style A="..." gives each
         speaker a natural-language direction in brackets (tone, pace); Gemini
         TTS follows it and does not read it aloud (checked by transcription).

Usage:
  python tools/tts.py key
  python tools/tts.py speak docs/narracao.txt public/voice/narracao.wav --model MODEL --voice VOICE \
         [--style "upbeat radio ad"] [--format mp3]
  python tools/tts.py dialogue docs/dialogo.txt audio/dialogo.wav --voice A=Laomedeia --voice B=Puck \
         [--model google/gemini-3.8-flash-tts] [--gap 0.25]

Status: follows OpenRouter's /audio/speech API.

@author Angatu Sistemas
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

KEY_FILE = Path.home() / ".angatu" / "openrouter.key"
OPENROUTER_URL = "https://openrouter.ai/api/v1/audio/speech"
GAP_SECONDS = 0.35


def read_paragraphs(script: Path) -> list[str]:
    text = script.read_text(encoding="utf-8")
    blocks = [" ".join(b.split()) for b in text.split("\n\n")]
    paragraphs = [b for b in blocks if b]
    if not paragraphs:
        sys.exit(f"{script} has no text.")
    return paragraphs


def save_key() -> None:
    if sys.stdin.isatty():
        key = getpass.getpass("OpenRouter API key (hidden): ").strip()
    else:
        key = sys.stdin.readline().strip()
    if not key.startswith("sk-or-"):
        sys.exit("That does not look like an OpenRouter key (sk-or-...). Nothing saved.")
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    KEY_FILE.write_text(key, encoding="utf-8")
    if os.name == "nt":  # readable by this Windows user only
        subprocess.run(
            ["icacls", str(KEY_FILE), "/inheritance:r", "/grant:r", f"{getpass.getuser()}:F"],
            check=False, capture_output=True,
        )
    else:
        KEY_FILE.chmod(0o600)
    print(f"saved to {KEY_FILE}")


def load_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not key:
        sys.exit("No OpenRouter key: ask the user for it and run 'tts.py key'.")
    return key


def take(key: str, text: str, target: Path, model: str, voice: str, fmt: str = "wav") -> None:
    body = json.dumps({
        "model": model,
        "input": text,
        "voice": voice,
        "response_format": fmt,  # FFmpeg reads the takes by content, whatever their extension
    }).encode("utf-8")
    request = urllib.request.Request(
        OPENROUTER_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            target.write_bytes(response.read())  # raw audio bytes, not JSON
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:400]
        sys.exit(f"OpenRouter {error.code}: {detail}")  # 401 key, 402 credits, 429 rate


def speak(script: Path, out: Path, model: str, voice: str, style: str = "", fmt: str = "wav") -> None:
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found (video-production.md, preflight).")
    paragraphs = read_paragraphs(script)
    key = load_key()
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"{model} · {voice} · {len(paragraphs)} paragraphs, {sum(map(len, paragraphs))} characters")

    with tempfile.TemporaryDirectory() as tmp:
        takes = []
        for index, paragraph in enumerate(paragraphs, start=1):
            print(f"paragraph {index}/{len(paragraphs)}", flush=True)
            path = Path(tmp) / f"p{index:03d}.wav"
            take(key, (f"[{style}] " if style else "") + paragraph, path, model=model, voice=voice, fmt=fmt)
            takes.append(path)

        inputs: list[str] = []
        chain = ""
        for index, path in enumerate(takes):
            inputs += ["-i", str(path)]
            pad = f"apad=pad_dur={GAP_SECONDS}" if index < len(takes) - 1 else "anull"
            chain += f"[{index}:a]{pad}[a{index}];"
        chain += "".join(f"[a{i}]" for i in range(len(takes))) + f"concat=n={len(takes)}:v=0:a=1[out]"
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
             "-filter_complex", chain, "-map", "[out]", str(out)],
            check=True,
        )
    print(f"wrote {out}")


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return float(out)


def dialogue(script: Path, out: Path, voices: dict[str, str], model: str, gap: float, styles: dict[str, str] | None = None) -> None:
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found (video-production.md, preflight).")
    lines = []
    for raw in script.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        who, sep, text = raw.partition(":")
        who = who.strip()
        if not sep or who not in voices:
            sys.exit(f"line without a known speaker ({', '.join(voices)}): {raw}")
        lines.append((who, " ".join(text.split())))
    if not lines:
        sys.exit(f"{script} has no lines.")
    key = load_key()
    takes_dir = out.parent / f"{out.stem}_takes"
    takes_dir.mkdir(parents=True, exist_ok=True)
    print(f"{model} · {voices} · {len(lines)} lines, {sum(len(t) for _, t in lines)} characters")
    takes = []
    for index, (who, text) in enumerate(lines, start=1):
        path = takes_dir / f"{index:02d}-{who}.wav"
        if not path.exists():  # re-running only generates the lines whose take was deleted
            print(f"line {index}/{len(lines)} ({who})", flush=True)
            style = (styles or {}).get(who, "")
            take(key, (f"[{style}] " if style else "") + text, path, model=model, voice=voices[who])
        takes.append(path)
    timeline, cursor = [], 0.0
    inputs: list[str] = []
    chain = ""
    for index, ((who, text), path) in enumerate(zip(lines, takes)):
        length = duration(path)
        timeline.append({"i": index + 1, "speaker": who, "voice": voices[who], "text": text,
                         "start": round(cursor, 3), "end": round(cursor + length, 3)})
        cursor += length + (gap if index < len(takes) - 1 else 0)
        inputs += ["-i", str(path)]
        pad = f"aresample=48000,apad=pad_dur={gap}" if index < len(takes) - 1 else "aresample=48000"
        chain += f"[{index}:a]{pad}[a{index}];"
    chain += "".join(f"[a{i}]" for i in range(len(takes))) + f"concat=n={len(takes)}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                    "-filter_complex", chain, "-map", "[out]", str(out)], check=True)
    (out.parent / f"{out.stem}.timeline.json").write_text(
        json.dumps({"total": round(cursor, 3), "lines": timeline}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out} ({cursor:.2f} s) and {out.stem}.timeline.json")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generated narration through OpenRouter.")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("key", help="save the user's OpenRouter API key for every later video")
    sp = sub.add_parser("speak", help="narrate a text file")
    sp.add_argument("script", type=Path, help="plain text, one paragraph per blank-line block")
    sp.add_argument("out", type=Path, help="output WAV, usually public/voice/narracao.wav")
    sp.add_argument("--model", required=True, help="the model the owner chose for this video")
    sp.add_argument("--voice", required=True, help="the voice the owner chose for this video")
    sp.add_argument("--style", default="", help="short direction placed in brackets before each paragraph")
    sp.add_argument("--format", default="wav", choices=["wav", "mp3"], help="audio format asked from the provider")
    dp = sub.add_parser("dialogue", help="two people talking, one take per line")
    dp.add_argument("script", type=Path, help='one line per turn: "A: texto"')
    dp.add_argument("out", type=Path, help="output WAV")
    dp.add_argument("--voice", action="append", required=True, help="SPEAKER=VoiceName, e.g. A=Laomedeia")
    dp.add_argument("--model", default="google/gemini-3.8-flash-tts")
    dp.add_argument("--gap", type=float, default=0.25)
    dp.add_argument("--style", action="append", default=[], help='SPEAKER="direção em linguagem natural" (Gemini TTS segue e não lê em voz alta)')
    args = ap.parse_args()

    if args.command == "key":
        save_key()
    elif args.command == "dialogue":
        voices = dict(v.split("=", 1) for v in args.voice)
        styles = dict(v.split("=", 1) for v in args.style)
        dialogue(args.script, args.out, voices, args.model, args.gap, styles)
    else:
        speak(args.script, args.out, args.model, args.voice, args.style, args.format)


if __name__ == "__main__":
    main()
