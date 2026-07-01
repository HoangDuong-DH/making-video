# -*- coding: utf-8 -*-
# 2 câu VO GIỚI THIỆU SẢN PHẨM (review style) — bổ sung phần "nói về sản phẩm".
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu
v = Vieneu()
VOICE = "Trúc Ly"
lines = {
    "rvo_prod": "Đây là em kem tẩy lông Velvet Sensitive, hàng Nga chính hãng, dịu nhẹ cực kỳ luôn nha!",
    "rvo_ingr": "Thành phần thiên nhiên nè: hoa cúc, vitamin E với dầu oliu, da nhạy cảm xài cũng ổn áp luôn á!",
}
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
for n, t in lines.items():
    a = v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.9, top_k=30, top_p=0.95, repetition_penalty=1.25)
    v.save(a, os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
