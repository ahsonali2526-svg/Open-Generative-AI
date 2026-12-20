"""Urdu subtitles for a video, free, on GitHub's computers.

Downloads the video or audio at URL, writes down the Urdu speech with Whisper large-v3
(faster-whisper, MIT) and saves an .srt subtitle file to out/. It also lists what it heard
in the run summary, which is a quick way to check that a clip's Urdu dialogue came out right.
"""
import os
import sys
import time
import urllib.request

from faster_whisper import WhisperModel

URL = os.environ.get("URL", "").strip()
LANG = os.environ.get("LANG_CODE", "ur").strip() or "ur"
SUMMARY = os.environ.get("GITHUB_STEP_SUMMARY")


def note(text):
    print(text, flush=True)
    if SUMMARY:
        with open(SUMMARY, "a") as f:
            f.write(text + "\n\n")


def stamp(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def main():
    if not URL.startswith("https://"):
        sys.exit("The link must start with https://")
    ext = os.path.splitext(URL.split("?")[0])[1] or ".mp4"
    path = os.path.abspath("input" + ext)
    req = urllib.request.Request(URL, headers={"User-Agent": "urdu-subtitles-workflow"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read(500_000_000))
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(path, language=LANG, beam_size=5)
    segs = [(s.start, s.end, s.text.strip()) for s in segs]
    os.makedirs("out", exist_ok=True)
    dest = os.path.join("out", f"subtitles-{time.strftime('%Y%m%d-%H%M%S')}.srt")
    with open(dest, "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(segs, 1):
            f.write(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n")
    note("### What Whisper heard\n" + "\n".join(f"- {a:.1f}-{b:.1f} s: {t}" for a, b, t in segs))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"file={dest}\n")


if __name__ == "__main__":
    main()
