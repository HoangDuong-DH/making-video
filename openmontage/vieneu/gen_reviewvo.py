# -*- coding: utf-8 -*-
# VO review NĂNG ĐỘNG cho ReviewReel v2 — voice Trúc Ly (trẻ trung) + cheerful + tuned.
# Thoại kiểu "review thật" (á/nha/luôn/chứ), KHÔNG phải packaging copy.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu

v = Vieneu()
VOICE = "Trúc Ly"
lines = {
    "rvo1_hook":   "Lông tay lông chân rậm rạp, diện váy ngắn áo hai dây mà ngại ghê á!",
    "rvo2_relate": "Cạo thì rát với thâm, wax thì đau, mà kem thường lại châm chích nữa chứ!",
    "rvo3_demo":   "Mình chỉ cần thoa kem Velvet lên, đợi tầm mười phút rồi gạt nhẹ thôi, lông sạch bong luôn nha!",
    "rvo4_result": "Xong da mịn mượt, êm ru, không hề đau rát, sờ vô thích cực luôn á!",
    "rvo5_cta":    "Hàng Nga chính hãng, đổi trả mười lăm ngày, bấm link giỏ hàng mua liền cho mình nha!",
}
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
for n, t in lines.items():
    a = v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.9, top_k=30, top_p=0.95, repetition_penalty=1.25)
    v.save(a, os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
