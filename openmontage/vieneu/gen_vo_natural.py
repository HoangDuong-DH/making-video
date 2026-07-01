# -*- coding: utf-8 -*-
# VO viết lại TỰ NHIÊN, logic, KHÔNG cường điệu, hạn chế particle (á/nha/luôn). Voice Trúc Ly cheerful.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu
v = Vieneu()
VOICE = "Trúc Ly"
lines = {
    "rvo1_hook":   "Lông tay lông chân rậm rạp, nhiều khi ngại diện đồ ngắn ghê.",
    "rvo2_relate": "Cạo thì nhanh mọc lại với hay bị thâm, wax thì đau, kem thường lại dễ châm chích.",
    "rvo_prod":    "Mình chuyển qua kem tẩy lông Velvet Sensitive của Nga, dịu nhẹ hơn hẳn.",
    "rvo3_demo":   "Cách dùng đơn giản: thoa kem lên, đợi khoảng mười phút rồi gạt nhẹ là sạch.",
    "rvo_ingr":    "Thành phần có hoa cúc, vitamin E và dầu oliu, nên da nhạy cảm vẫn dùng được.",
    "rvo4_result": "Sau khi dùng da mịn hẳn, không rát, sờ vào thấy thích thật.",
    "rvo5_cta":    "Hàng Nga chính hãng, đổi trả mười lăm ngày, ai cần thì ghé giỏ hàng nha.",
}
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
for n, t in lines.items():
    a = v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.8, top_k=25, top_p=0.95, repetition_penalty=1.2)
    v.save(a, os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
