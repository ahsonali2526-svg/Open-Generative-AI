"""Urdu voices and Urdu subtitles, free, on GitHub's computers.

Two jobs, picked by MODE:
  speak       Reads LINES (one Urdu sentence per line) aloud with urdu-matcha-tts
              (Apache-2.0, one narrator voice) and the Vocos vocoder. Saves one .wav per line
              plus all lines joined, zipped as out/voices-<time>.zip. PACE above 1 is slower.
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
    import onnxruntime as ort
    import soundfile as sf
    import torch
    from huggingface_hub import hf_hub_download
    from vocos import Vocos

    texts = [ln.split("|", 1)[-1].strip() for ln in LINES.replace("\\n", "\n").splitlines() if ln.strip()]
    texts = [t for t in texts if t]
    if not texts:
        sys.exit("Write one Urdu sentence per line.")
    repo = "AhsanTalal/urdu-matcha-tts"
    vocab = json.load(open(hf_hub_download(repo, "vocab.json"), encoding="utf-8"))
    sess = ort.InferenceSession(hf_hub_download(repo, "matcha_tts.onnx"), providers=["CPUExecutionProvider"])
    vocos = Vocos.from_pretrained("charactr/vocos-mel-22khz")
    rate = 22050
    space = vocab.get(" ", 0)
    os.makedirs(OUT, exist_ok=True)
    files, joined, wmodel, report = [], [], None, []
    for i, text in enumerate(texts, 1):
        start = time.time()
        ids = [0]
        for ch in text:
            ids += [vocab.get(ch, space), 0]
        x = np.array([ids], dtype=np.int64)
        outs = sess.run(None, {"x": x, "x_lengths": np.array([x.shape[1]], dtype=np.int64),
                                "scales": np.array([0.667, float(os.environ.get("PACE", "1.0"))], dtype=np.float32)})
        mel = torch.from_numpy(outs[0]).float()
        with torch.no_grad():
            audio = vocos.decode(mel).squeeze().numpy().astype("float32")
        fname = os.path.join(OUT, f"line-{i:02d}.wav")
        sf.write(fname, audio, rate)
        files.append(fname)
        joined += [audio, np.zeros(int(rate * 0.6), dtype="float32")]
        segs, wmodel = heard(fname, wmodel)
        got = " ".join(t for _, _, t in segs)
        report.append(f"| {i} | {text} | {got} | {len(audio) / rate:.1f} s | {time.time() - start:.0f} s |")
    sf.write(os.path.join(OUT, "all-lines.wav"), np.concatenate(joined), rate)
    note("### Lines read aloud, and what Whisper heard back\n| # | Written | Heard | Length | Took |\n|---|---|---|---|---|\n" + "\n".join(report))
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
