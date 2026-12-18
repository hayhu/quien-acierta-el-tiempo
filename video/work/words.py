"""Transcribe cada frase de la narración (faster-whisper small) para verificarla y obtener tiempos por palabra."""
import json
from faster_whisper import WhisperModel
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd
def load(f):
    sr, y = wavfile.read(f)
    y = y.astype('float32') / (32768.0 if y.dtype == np.int16 else 1.0)
    y = y.mean(1) if y.ndim > 1 else y
    g = gcd(sr, 16000)
    return resample_poly(y, 16000 // g, sr // g).astype('float32')
m = WhisperModel("small", device="cpu", compute_type="int8")
meta = json.load(open("assets/voice/narration.json", encoding="utf-8"))
out = {}
for k in sorted(meta):
    segs, _ = m.transcribe(load(f"assets/voice/{k}.wav"), language="es", word_timestamps=True, beam_size=5)
    ws = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
    out[k] = ws
    print(k, "|", meta[k]["text"], "\n    oído:", " ".join(w["w"] for w in ws), flush=True)
json.dump(out, open("work/words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
