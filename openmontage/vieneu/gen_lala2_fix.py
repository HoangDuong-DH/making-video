# -*- coding: utf-8 -*-
# regen CHỈ w2 (bản đầu 18.1c/s hơi vội) — 8 attempt, chấm điểm ưu tiên cps~14, cùng pattern gen_lala2.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate
VOICE = "Trúc Ly"
text = "Còn đây là bản cười tít mắt khi vớ được cuốn sách vải."
def trim_sil(a, thr_ratio=0.02, pad=int(0.05*SR)):
    a = np.asarray(a, dtype=np.float32)
    if a.size==0: return a
    amp=np.abs(a); thr=max(1e-4, amp.max()*thr_ratio); idx=np.where(amp>thr)[0]
    if idx.size==0: return a
    return a[max(0,idx[0]-pad):min(len(a),idx[-1]+pad)]
from pathlib import Path as _P
out = str(_P(__file__).resolve().parents[1] / "remotion-composer" / "public")
nchar=len(text); best=None
for attempt in range(8):
    a=v.infer(text, voice=VOICE, emotion="cheerful", temperature=0.8, top_k=25, top_p=0.95, repetition_penalty=1.2)
    a=trim_sil(a); dur=len(a)/SR; cps=nchar/dur if dur>0 else 0; score=abs(cps-14)
    print(f"  w2 try{attempt}: {dur:.2f}s {cps:.1f}c/s", flush=True)
    if best is None or score<best[3]: best=(a,dur,cps,score)
    if 12.0<=cps<=16.0: break
v.save(best[0], os.path.join(out, "w2.wav"))
flag="OK" if 10.0<=best[2]<=18.0 else "WARN"
print(f"SAVE w2 {best[1]:.2f}s {best[2]:.1f}c/s [{flag}]", flush=True)
print("DONE", flush=True)
