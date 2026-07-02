# -*- coding: utf-8 -*-
# VO LALALA Baby v2 — "HAI THẾ GIỚI CỦA BÉ" (concept cặp đối lập), 7 câu mẹ KỂ CHUYỆN khớp 7 beat,
# 48kHz, Trúc Ly cheerful (pattern gen_lala / gen_alovo2). KHÔNG giọng bán hàng.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate
print("sr", SR, flush=True)
VOICE = "Trúc Ly"
lines = {
 "w1": "Bé nhà mình có hai phiên bản, đây là bản khóc nhè.",
 "w2": "Còn đây là bản cười tít mắt khi vớ được cuốn sách vải.",
 "w3": "Đồ chơi chớp nháy ồn ào, bé nghịch một lúc là chán.",
 "w4": "Sách vải thì êm dịu, sột soạt nhẹ, bé sờ bé gặm cả buổi.",
 "w5": "Mình từng dí điện thoại cho con, để được yên vài phút.",
 "w6": "Giờ hai mẹ con lật từng trang, vừa chơi vừa học từ mới.",
 "w7": "Sách dạy bé về đối lập, còn mẹ thì chọn phía trang sách.",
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
