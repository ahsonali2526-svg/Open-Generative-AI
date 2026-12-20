"""Urdu voices and Urdu subtitles, free, on GitHub's computers.

Two jobs, picked by MODE:
  speak       Reads LINES (one per line, "voice | Urdu text") aloud with Indic Parler-TTS
              (AI4Bharat, Apache-2.0, Urdu supported). "voice" is a plain-English description
              such as "young man, soft and hesitant". Saves one .wav per line plus all lines
              joined, zipped as out/voices-<time>.zip.
  transcribe  Writes down the Urdu speech in the file at URL with Whisper large-v3
              (faster-whisper) and saves an .srt subtitle file to out/.
Also writes what it heard into the run summary, so a voice can be checked without listening.
"""
import json
import os
import re
import sys
import time
import urllib.request
import zipfile

MODE = os.environ.get("MODE", "speak").strip()
LINES = os.environ.get("LINES", "")
URL = os.environ.get("URL", "").strip()
OUT = "out"
SUMMARY = os.environ.get("GITHUB_STEP_SUMMARY")
STAMP = time.strftime("%Y%m%d-%H%M%S")
VOICES = {
    "narrator": "A calm adult man with a deep, clear voice narrates slowly and expressively. Very clear audio, no background noise.",
    "young": "A young man in his early twenties speaks softly and hesitantly with a slightly low pitch and slow pace. Very clear audio, no background noise.",
    "father": "An older man in his fifties speaks warmly and slowly in a deep, slightly rough voice. Very clear audio, no background noise.",
    "rich": "A confident young man speaks in a mocking, expressive tone at a moderate pace. Very clear audio, no background noise.",
    "gruff": "A middle-aged man speaks loudly and fast in a gruff, harsh voice. Very clear audio, no background noise.",
    "nervous": "A nervous middle-aged man speaks quietly and quickly, almost whispering. Very clear audio, no background noise.",
}


def note(text):
    print(text, flush=True)
    if SUMMARY:
        with open(SUMMARY, "a") as f:
            f.write(text + "\n\n")


def heard(path, model=None):
    from faster_whisper import WhisperModel
    model = model or WhisperModel("large-v3", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(path, language="ur", beam_size=5, vad_filter=False)
    return [(s.start, s.end, s.text.strip()) for s in segs], model


def srt_time(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def transcribe():
    if not URL.startswith("https://"):
        sys.exit("The link must start with https://")
    ext = os.path.splitext(URL.split("?")[0])[1] or ".mp4"
    path = os.path.abspath("input" + ext)
    req = urllib.request.Request(URL, headers={"User-Agent": "urdu-voice-workflow"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read(300_000_000))
    segs, _ = heard(path)
    os.makedirs(OUT, exist_ok=True)
    dest = os.path.join(OUT, f"subtitles-{STAMP}.srt")
    with open(dest, "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(segs, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n")
    note("### What Whisper heard\n" + "\n".join(f"- {a:.1f}-{b:.1f} s: {t}" for a, b, t in segs))
    return dest


def speak():
    import numpy as np
    import soundfile as sf
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer

    items = []
    for raw in LINES.replace("\\n", "\n").splitlines():
        if "|" not in raw:
            continue
        voice, text = (x.strip() for x in raw.split("|", 1))
        if text:
            items.append((voice, text))
    if not items:
        sys.exit('Write one line per sentence as "voice | Urdu text".')
    torch.manual_seed(int(os.environ.get("SEED", "7")))
    name = "ai4bharat/indic-parler-tts"
    model = ParlerTTSForConditionalGeneration.from_pretrained(name)
    tok = AutoTokenizer.from_pretrained(name)
    dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
    rate = model.config.sampling_rate
    os.makedirs(OUT, exist_ok=True)
    files, joined, wmodel, report = [], [], None, []
    for i, (voice, text) in enumerate(items, 1):
        desc = VOICES.get(voice.lower(), voice)
        start = time.time()
        d = dtok(desc, return_tensors="pt")
        p = tok(text, return_tensors="pt")
        audio = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                               prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
        audio = audio.cpu().numpy().squeeze().astype("float32")
        fname = os.path.join(OUT, f"line-{i:02d}-{re.sub(r'[^a-z0-9]+', '-', voice.lower())[:20]}.wav")
        sf.write(fname, audio, rate)
        files.append(fname)
        joined += [audio, np.zeros(int(rate * 0.6), dtype="float32")]
        segs, wmodel = heard(fname, wmodel)
        got = " ".join(t for _, _, t in segs)
        report.append(f"| {i} | {voice} | {text} | {got} | {len(audio) / rate:.1f} s | {time.time() - start:.0f} s |")
    sf.write(os.path.join(OUT, "all-lines.wav"), np.concatenate(joined), rate)
    note("### Lines read aloud, and what Whisper heard back\n| # | Voice | Written | Heard | Length | Took |\n|---|---|---|---|---|---|\n" + "\n".join(report))
    dest = os.path.join(OUT, f"voices-{STAMP}.zip")
    with zipfile.ZipFile(dest, "w") as z:
        for f in files + [os.path.join(OUT, "all-lines.wav")]:
            z.write(f, os.path.basename(f))
    return dest


if __name__ == "__main__":
    out = transcribe() if MODE == "transcribe" else speak()
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"file={out}\n")
