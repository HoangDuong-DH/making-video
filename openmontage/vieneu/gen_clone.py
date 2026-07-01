# -*- coding: utf-8 -*-
"""
gen_clone.py — OPTION: clone a REAL human voice for the whole ReviewReel.
Drop a clean ~30-60s recording (phone is fine, energetic female VN reviewer tone) at:
    D:\\OpenMontage\\vieneu\\ref\\reviewer.wav
then run this. VieNeu v3turbo clones that voice for ALL 7 narration lines → the video speaks
in that real person's voice (the path to "con người nhất").
"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu

REF = r"D:\KOC-Video-Studio\openmontage\vieneu\ref\reviewer.wav"
if not os.path.exists(REF):
    print("!! Chưa có file mẫu. Thả bản thu ~60s vào:", REF)
    sys.exit(1)

v = Vieneu()
lines = {
    "rvo1_hook":   "Lông tay lông chân rậm rạp, diện váy ngắn áo hai dây mà ngại ghê á!",
    "rvo2_relate": "Cạo thì rát với thâm, wax thì đau, mà kem thường lại châm chích nữa chứ!",
    "rvo_prod":    "Đây là em kem tẩy lông Velvet Sensitive, hàng Nga chính hãng, dịu nhẹ cực kỳ luôn nha!",
    "rvo3_demo":   "Mình chỉ cần thoa kem Velvet lên, đợi tầm mười phút rồi gạt nhẹ thôi, lông sạch bong luôn nha!",
    "rvo_ingr":    "Thành phần thiên nhiên nè: hoa cúc, vitamin E với dầu oliu, da nhạy cảm xài cũng ổn áp luôn á!",
    "rvo4_result": "Xong da mịn mượt, êm ái, không hề đau rát, sờ vô thích cực luôn á!",
    "rvo5_cta":    "Hàng Nga chính hãng, đổi trả mười lăm ngày, bấm link giỏ hàng mua liền cho mình nha!",
}
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
for n, t in lines.items():
    a = v.infer(t, ref_audio=REF, emotion="cheerful", temperature=0.85, top_k=30, repetition_penalty=1.2)
    v.save(a, os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE — chạy lại bước process VO (ffmpeg chain) để ra *_p.mp3 rồi render.", flush=True)
