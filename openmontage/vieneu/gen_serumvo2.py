# -*- coding: utf-8 -*-
# VO Serum — câu NGẮN, trim silence, siết sampling chống loop. Trúc Ly natural.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
VOICE = "Trúc Ly"
SR = 24000

lines = {
 "svo1_hook":    "Da sau tuổi hai lăm hay xỉn màu, khô, với vài nếp nhăn li ti.",
 "svo2a_fear":   "Muốn thử retinol mà sợ khô, sợ bong, đúng không?",
 "svo2b_fear":   "Em này là retinol dịu nhẹ, thêm B ba với vitamin E nâng đỡ, nên da đỡ khô căng.",
 "svo3_value":   "Một lọ gộp tới năm dưỡng chất, đỡ phải dùng nhiều serum lẻ.",
 "svo4_texture": "Kết cấu lỏng nhẹ như giọt nước, thấm nhanh, không nhờn rít.",
 "svo5_eye":     "Dịu tới mức dùng được cả vùng quanh mắt, người mới bắt đầu cũng hợp.",
 "svo6_howto":   "Tối làm sạch da, nhỏ vài giọt vỗ nhẹ cho thấm, sáng nhớ chống nắng nha.",
 "svo7_trust":   "Hàng Nga chính hãng, có tem phụ tiếng Việt và mã QR soi nguồn gốc.",
 "svo8_cta":     "Đang có ưu đãi, ai cần chăm da thì ghé giỏ hàng nha.",
}

def trim_sil(a, thr_ratio=0.02, pad=int(0.06*SR)):
    a = np.asarray(a, dtype=np.float32)
    if a.size == 0: return a
    amp = np.abs(a)
    thr = max(1e-4, amp.max() * thr_ratio)
    idx = np.where(amp > thr)[0]
    if idx.size == 0: return a
    s = max(0, idx[0] - pad); e = min(len(a), idx[-1] + pad)
    return a[s:e]

out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
for n, t in lines.items():
    # plausible natural length: ~13.5 vn-chars/sec; loop if much longer
    expect = len(t) / 13.5
    best = None
    for attempt in range(3):
        a = v.infer(t, voice=VOICE, emotion="natural", temperature=0.68,
                    top_k=20, top_p=0.9, repetition_penalty=1.4, max_new_frames=300)
        a = trim_sil(a)
        dur = len(a) / SR
        print(f"  {n} try{attempt}: {dur:.2f}s (expect~{expect:.1f})", flush=True)
        if best is None or dur < best[1]:
            best = (a, dur)
        if dur <= expect * 1.35 and dur >= expect * 0.7:
            break
    import soundfile as sf
    sf.write(os.path.join(out, n + ".wav"), best[0], SR)
    print("OK", n, f"{best[1]:.2f}s", flush=True)
print("DONE", flush=True)
