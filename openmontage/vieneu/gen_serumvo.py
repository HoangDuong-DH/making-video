# -*- coding: utf-8 -*-
# VO Serum Retinol Beauty Visage — fear-first, tự nhiên, KHÔNG cường điệu, compliant.
# Giọng dịu "Ngọc Lan", emotion natural, particle ít (á/nha).
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu
import soundfile as sf
v = Vieneu()
VOICE = "Ngọc Lan"
SR = 24000
lines = {
 "svo1_hook":   "Da sau hai lăm hay xỉn màu, khô, với mấy nếp nhăn li ti, soi gương là thấy liền.",
 "svo2_fear":   "Nhiều người muốn thử retinol mà sợ khô sợ bong đúng không. Em này là retinol dịu nhẹ, có thêm B ba, vitamin E và cấp ẩm nên da đỡ khô căng hơn hẳn.",
 "svo3_value":  "Một lọ mà gộp tới năm dưỡng chất, đỡ phải dùng nhiều loại serum lẻ.",
 "svo4_texture":"Kết cấu lỏng nhẹ như giọt nước á, thấm nhanh, không nhờn rít.",
 "svo5_eye":    "Dịu tới mức dùng được cả vùng da quanh mắt, ai mới bắt đầu retinol cũng hợp.",
 "svo6_howto":  "Cách dùng cũng dễ: tối làm sạch da rồi nhỏ vài giọt vỗ nhẹ cho thấm, sáng thì nhớ kem chống nắng nha.",
 "svo7_trust":  "Hàng Nga chính hãng, có tem phụ tiếng Việt và mã QR soi được nguồn gốc cho yên tâm.",
 "svo8_cta":    "Đang có ưu đãi nên ai cần chăm da sau hai lăm thì ghé giỏ hàng nha.",
}
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
for n, t in lines.items():
    best = None
    for attempt in range(2):
        a = v.infer(t, voice=VOICE, emotion="natural", temperature=0.75,
                    top_k=25, top_p=0.92, repetition_penalty=1.3, max_new_frames=320)
        dur = len(a) / SR
        print(f"  {n} try{attempt}: {dur:.2f}s", flush=True)
        if best is None or dur < best[1]:
            best = (a, dur)
        # expected ~ len/13 chars-per-sec; accept if not absurdly long
        if dur < max(4.0, len(t)/11.0):
            break
    v.save(best[0], os.path.join(out, n + ".wav"))
    print("OK", n, f"{best[1]:.2f}s", flush=True)
print("DONE", flush=True)
