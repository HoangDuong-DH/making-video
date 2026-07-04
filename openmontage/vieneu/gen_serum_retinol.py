# -*- coding: utf-8 -*-
# VO Beauty Visage RETINOL+ Multivitamin serum — 7 câu khớp 7 beat, 48kHz, Trúc Ly nhẹ nhàng tư vấn.
# Compliance mỹ phẩm bề mặt: mịn mượt / mềm mại / căng bóng ẩm / sáng đều / rạng rỡ / dưỡng đêm. "Nga" = xuất xứ.
# Pattern: gen_lala.py (retry + trim silence + CPS target ~14 c/s + SAVE log để lấy độ dài beat).
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate
print("sr", SR, flush=True)
VOICE = "Trúc Ly"
lines = {
 "sv1": "Bước dưỡng mình mê nhất mỗi tối là serum Retinol của Beauty Visage.",
 "sv2": "Cuối ngày da hay khô ráp xỉn màu, nhìn thiếu sức sống ghê.",
 "sv3": "Kết cấu lỏng nhẹ thấm nhanh, có retinol và multivitamin dưỡng da.",
 "sv4": "Da mình dần mịn mượt hơn, căng bóng ẩm và sáng đều màu.",
 "sv5": "Sáng dậy da mềm mại rạng rỡ hẳn, sờ vào là thích luôn.",
 "sv6": "Hàng chính hãng nhập từ Nga nên mình khá yên tâm khi dùng.",
 "sv7": "Ai muốn thêm bước dưỡng đêm thì ghé giỏ hàng nha cả nhà.",
}
def trim_sil(a, thr_ratio=0.02, pad=int(0.05*SR)):
    a = np.asarray(a, dtype=np.float32)
    if a.size==0: return a
    amp=np.abs(a); thr=max(1e-4, amp.max()*thr_ratio); idx=np.where(amp>thr)[0]
    if idx.size==0: return a
    return a[max(0,idx[0]-pad):min(len(a),idx[-1]+pad)]
from pathlib import Path as _P
out = str(_P(__file__).resolve().parents[1] / "remotion-composer" / "public")
report=[]
for n,t in lines.items():
    nchar=len(t); best=None
    for attempt in range(4):
        a=v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.8, top_k=25, top_p=0.95, repetition_penalty=1.2)
        a=trim_sil(a); dur=len(a)/SR; cps=nchar/dur if dur>0 else 0; score=abs(cps-14)
        print(f"  {n} try{attempt}: {dur:.2f}s {cps:.1f}c/s", flush=True)
        if best is None or score<best[3]: best=(a,dur,cps,score)
        if 11.0<=cps<=17.0: break
    v.save(best[0], os.path.join(out, n+".wav"))
    flag="OK" if 10.0<=best[2]<=18.0 else "WARN"; report.append((n,best[1],best[2],flag))
    print(f"SAVE {n} {best[1]:.2f}s {best[2]:.1f}c/s [{flag}]", flush=True)
print("RESULT:", "ALL PASS" if all(r[3]=="OK" for r in report) else "WARN", flush=True)
print("DONE", flush=True)
