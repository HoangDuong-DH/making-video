import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_combo": ("Combo Hai Ốc Sên cho đủ liệu trình phục hồi căng mịn. "
                 "Lên Trọn Bộ để thêm sáng da và săn chắc, mua bộ tiết kiệm nhất."),
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
