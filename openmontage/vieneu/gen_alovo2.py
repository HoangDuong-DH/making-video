# -*- coding: utf-8 -*-
# VO Eveline v2 — GỌN còn 6 câu (~40s video), 48000Hz, Trúc Ly cheerful, mạch lạc, self-test.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate
print("sr", SR, flush=True)
VOICE = "Trúc Ly"
lines = {
 "avo1_hero":  "Tẩy trang mình mê nhất dạo này là em nước tẩy trang lô hội collagen của Eveline, vừa tẩy sạch makeup mà vừa dưỡng da luôn.",
 "avo2_pain":  "Tại hồi trước lau xong da cứ khô căng, có khi cay xè mắt mà lau hoài vẫn không sạch lớp makeup lì.",
 "avo3_demo":  "Còn em này makeup lì hay chống nước gì cũng bay chỉ sau một lần lau, nhẹ tay thôi chứ không cần chà mạnh.",
 "avo4_three": "Hay là nó làm ba việc một bước: sạch sâu, cấp ẩm dưỡng da, dịu nhẹ không cồn, thành phần tới chín mươi sáu phần trăm thiên nhiên.",
 "avo5_trust": "Em này hàng chính hãng nhập khẩu Châu Âu, có kiểm nghiệm da liễu với tem chống giả đầy đủ nên mình yên tâm.",
 "avo6_cta":   "Chai năm trăm ml xài bền hai ba tháng, đang ưu đãi mua combo, ai cần thì ghé giỏ hàng nha.",
}
def trim_sil(a, thr_ratio=0.02, pad=int(0.05*SR)):
    a = np.asarray(a, dtype=np.float32)
    if a.size==0: return a
    amp=np.abs(a); thr=max(1e-4, amp.max()*thr_ratio); idx=np.where(amp>thr)[0]
    if idx.size==0: return a
    return a[max(0,idx[0]-pad):min(len(a),idx[-1]+pad)]
from pathlib import Path as _P
out = str(_P(__file__).resolve().parents[1] / "remotion-composer" / "public")  # portable (audit A-L7)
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
