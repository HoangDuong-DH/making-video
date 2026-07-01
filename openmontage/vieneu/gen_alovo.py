# -*- coding: utf-8 -*-
# VO Eveline Aloe+Collagen Micellar — 48000Hz (v.save), Trúc Ly cheerful, MẠCH LẠC, self-test.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate  # 48000
print("sample_rate", SR, flush=True)
VOICE = "Trúc Ly"

lines = {
 "avo1_hero":  "Tẩy trang mà mình mê nhất dạo này là em nước tẩy trang lô hội collagen của Eveline nè, vừa tẩy sạch makeup mà vừa dưỡng da luôn.",
 "avo2_pain":  "Tại hồi trước xài mấy loại khác, lau xong da cứ khô căng, có khi còn cay xè mắt mà lau hoài không sạch lớp makeup lì.",
 "avo3_demo":  "Còn em này thì makeup lì hay chống nước gì cũng bay chỉ sau một lần lau, mà nhẹ tay thôi chứ không cần chà xát mạnh.",
 "avo4_three": "Hay ở chỗ nó làm ba việc trong một bước luôn: làm sạch sâu, cấp ẩm dưỡng da, với lại dịu nhẹ vì không có cồn.",
 "avo5_ingr":  "Thành phần thì toàn thứ lành tính, nào lô hội, rau má, collagen thực vật, tới chín mươi sáu phần trăm là từ thiên nhiên.",
 "avo6_howto": "Cách dùng cũng dễ, thấm đẫm ra bông rồi lau nhẹ khắp mặt mắt môi, chỗ nào makeup lì thì giữ bông vài giây cho trôi rồi lau lại.",
 "avo7_trust": "Em này hàng chính hãng nhập khẩu Châu Âu, sản xuất ở Ba Lan, có kiểm nghiệm da liễu với tem chống giả đầy đủ nên mình yên tâm.",
 "avo8_cta":   "Chai năm trăm ml xài bền hai ba tháng lận, đang có ưu đãi mua combo nữa, ai cần thì ghé giỏ hàng nha.",
}

def trim_sil(a, thr_ratio=0.02, pad=int(0.05*SR)):
    a = np.asarray(a, dtype=np.float32)
    if a.size == 0: return a
    amp = np.abs(a); thr = max(1e-4, amp.max()*thr_ratio)
    idx = np.where(amp > thr)[0]
    if idx.size == 0: return a
    return a[max(0, idx[0]-pad):min(len(a), idx[-1]+pad)]

out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
report = []
for n, t in lines.items():
    nchar = len(t); best = None
    for attempt in range(4):
        a = v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.8, top_k=25, top_p=0.95, repetition_penalty=1.2)
        a = trim_sil(a); dur = len(a)/SR; cps = nchar/dur if dur>0 else 0
        score = abs(cps-14)
        print(f"  {n} try{attempt}: {dur:.2f}s {cps:.1f}c/s", flush=True)
        if best is None or score < best[3]: best = (a, dur, cps, score)
        if 11.0 <= cps <= 17.0: break
    v.save(best[0], os.path.join(out, n + ".wav"))
    flag = "OK" if 10.0 <= best[2] <= 18.0 else "WARN"
    report.append((n, best[1], best[2], flag))
    print(f"SAVE {n} {best[1]:.2f}s {best[2]:.1f}c/s [{flag}]", flush=True)
print("==== SELF-TEST ====", flush=True)
for n,d,cps,flag in report: print(f"  {flag:4} {n:12} {d:5.2f}s {cps:5.1f}c/s", flush=True)
print("RESULT:", "ALL PASS" if all(r[3]=="OK" for r in report) else "HAS WARN", flush=True)
print("DONE", flush=True)
