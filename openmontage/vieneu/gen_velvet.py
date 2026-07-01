import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_vv1": "Lông tay, lông chân rậm rạp khiến bạn ngại diện váy ngắn, áo hai dây, hay đi biển?",
    "vo_vv2": "Đã có kem tẩy lông Velvet Sensitive. Sạch lông dịu nhẹ, cho cả làn da nhạy cảm.",
    "vo_vv3": "Không đau rát như wax, không gốc đen như dao cạo, không châm chích như kem thường.",
    "vo_vv4": "Bộ ba dưỡng chất thiên nhiên: hoa cúc làm dịu, vitamin E dưỡng da, dầu oliu mềm mịn.",
    "vo_vv5": "Chỉ bốn bước: thoa kem, đợi mười đến mười lăm phút, gạt nhẹ bằng thìa, rồi rửa sạch.",
    "vo_vv6": "Dùng được cho vùng nách, tay, chân, và cả vùng bikini nhạy cảm.",
    "vo_vv7": "Da mịn màng, êm ái, không đau rát, để bạn tự tin tỏa sáng mỗi ngày.",
    "vo_vv8": "Velvet chính hãng Nga. Miễn phí ship, đổi trả bảy ngày. Đặt mua ngay hôm nay!",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
