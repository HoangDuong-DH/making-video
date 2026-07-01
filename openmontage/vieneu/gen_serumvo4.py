# -*- coding: utf-8 -*-
# VO Serum v4 — FIX GỐC: VieNeu xuất 48000Hz. Dùng v.save (48000), KHÔNG atempo.
# Trúc Ly cheerful (giọng video trước). Self-test chars/giây để bắt lỗi loop/slow.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate  # 48000
print("VieNeu sample_rate =", SR, flush=True)
VOICE = "Trúc Ly"

lines = {
 "svo1_hook":    "Qua tuổi hai lăm á, soi gương là mình thấy da xỉn xỉn, khô khô, còn mấy nếp nhăn li ti quanh mắt nữa.",
 "svo2a_fear":   "Nghe khen retinol hợp da kiểu này, mình muốn thử mà cứ sợ khô với bong nên chần chừ hoài.",
 "svo2b_fear":   "Xong mình kiếm được em serum Retinol của Nga này, retinol dịu nhẹ mà thêm B ba với vitamin E nâng đỡ nên da đỡ khô căng hẳn.",
 "svo3_value":   "Hay nhất là một lọ nhỏ mà gói tới năm dưỡng chất, đỡ phải gom serum lẻ tùm lum.",
 "svo4_texture": "Thoa lên là mê liền nha, lỏng nhẹ như nước, vỗ nhẹ cái thấm ngay, không nhờn rít gì hết.",
 "svo5_eye":     "Em dịu tới mức dùng được cả vùng quanh mắt, nên ai mới làm quen retinol như mình cũng hợp.",
 "svo6_howto":   "Cách xài cũng dễ, tối làm sạch da rồi nhỏ vài giọt vỗ nhẹ cho thấm, ban ngày nhớ chống nắng kỹ nha.",
 "svo7_trust":   "Em này hàng Nga chính hãng, nhập khẩu chính ngạch có tem phụ tiếng Việt, đang ưu đãi nên ghé giỏ hàng nha.",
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
    nchar = len(t)
    best = None  # (audio, dur, cps, score)
    for attempt in range(4):
        a = v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.8,
                    top_k=25, top_p=0.95, repetition_penalty=1.2)
        a = trim_sil(a)
        dur = len(a)/SR
        cps = nchar/dur if dur > 0 else 0
        # natural VN speech ~ 11..17 chars/sec; score = distance from 14
        score = abs(cps - 14)
        print(f"  {n} try{attempt}: {dur:.2f}s  {cps:.1f} c/s", flush=True)
        if best is None or score < best[3]:
            best = (a, dur, cps, score)
        if 11.0 <= cps <= 17.0:
            break
    v.save(best[0], os.path.join(out, n + ".wav"))
    flag = "OK" if 10.0 <= best[2] <= 18.0 else "WARN"
    report.append((n, best[1], best[2], flag))
    print(f"SAVE {n} {best[1]:.2f}s {best[2]:.1f}c/s [{flag}]", flush=True)

print("==== SELF-TEST ====", flush=True)
for n, d, cps, flag in report:
    print(f"  {flag:4} {n:14} {d:5.2f}s {cps:5.1f} c/s", flush=True)
warns = [r for r in report if r[3] != "OK"]
print("RESULT:", "ALL PASS" if not warns else f"{len(warns)} WARN", flush=True)
print("DONE", flush=True)
