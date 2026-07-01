import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_n3": "Đã có Xịt Tinh Dầu Sả Chanh.",
    "vo_n4": "Được chiết xuất từ tinh dầu sả và chanh thiên nhiên.",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
