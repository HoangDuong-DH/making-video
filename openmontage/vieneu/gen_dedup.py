import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_n4": "Được chiết xuất từ tinh dầu sả chanh nguyên chất.",
    "vo_n5": "Xua đuổi côn trùng bằng chính hương the mát của sả chanh.",
    "vo_n6": "Công thức thiên nhiên dịu nhẹ, vẫn khử sạch mùi tanh và mùi dầu mỡ nhờ cồn thực phẩm lành tính.",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
