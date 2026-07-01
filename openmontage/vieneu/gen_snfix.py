import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_sa2": "Sê-rum ốc sên Nga, Beauty Visage. Tinh chất ốc sên cô đặc, cấp ẩm chuyên sâu, làm dịu và phục hồi làn da.",
    "vo_sa7": "Beauty Visage ốc sên, chính hãng Nga. Miễn phí ship, đổi trả mười lăm ngày. Đặt mua ngay hôm nay!",
    "vo_combo": "Combo Hai ốc sên, đủ liệu trình phục hồi căng mịn. Lên Trọn Bộ để thêm sáng da và săn chắc, mua bộ tiết kiệm nhất.",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
