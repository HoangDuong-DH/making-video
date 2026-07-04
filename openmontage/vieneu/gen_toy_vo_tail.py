# -*- coding: utf-8 -*-
"""Generate the final tail line for the toy demo voiceover."""
import io
import sys
from pathlib import Path

import numpy as np
from vieneu import Vieneu

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

v = Vieneu()
SR = v.sample_rate
VOICE = "Trúc Ly"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "incoming" / "toy_vo_sync"
OUT.mkdir(parents=True, exist_ok=True)

TEXT = "Mẹ chọn đúng loại theo tháng tuổi là bé chơi được lâu và hứng thú hơn nha."


def trim_silence(audio, thr_ratio=0.02, pad_seconds=0.05):
    data = np.asarray(audio, dtype=np.float32)
    if data.size == 0:
        return data
    amp = np.abs(data)
    threshold = max(1e-4, amp.max() * thr_ratio)
    idx = np.where(amp > threshold)[0]
    if idx.size == 0:
        return data
    pad = int(pad_seconds * SR)
    return data[max(0, idx[0] - pad):min(len(data), idx[-1] + pad)]


best = None
for attempt in range(4):
    audio = v.infer(
        TEXT,
        voice=VOICE,
        emotion="cheerful",
        temperature=0.8,
        top_k=25,
        top_p=0.95,
        repetition_penalty=1.2,
    )
    audio = trim_silence(audio)
    dur = len(audio) / SR
    cps = len(TEXT) / dur if dur else 0
    score = abs(cps - 14)
    print(f"toy_14 try{attempt}: {dur:.2f}s {cps:.1f}c/s", flush=True)
    if best is None or score < best[3]:
        best = (audio, dur, cps, score)
    if 11.0 <= cps <= 17.0:
        break

output = OUT / "toy_14.wav"
v.save(best[0], str(output))
print(f"SAVE {output} {best[1]:.2f}s {best[2]:.1f}c/s", flush=True)
print("DONE", flush=True)
