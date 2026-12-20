"""Write down the Urdu speech in one clip with Whisper large-v3 and save it next to the clip as .txt."""
import os
import subprocess

import imageio_ffmpeg
import numpy as np
from faster_whisper import WhisperModel

path = os.environ["FILE"]
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     check=True, capture_output=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
segs, _ = model.transcribe(audio, language="ur", beam_size=5, vad_filter=False)
lines = [f"{s.start:.2f}\t{s.end:.2f}\t{s.text.strip()}" for s in segs]
out = os.path.splitext(path)[0] + ".txt"
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
