import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_vcombo": "Mua combo càng nhiều, càng tiết kiệm. Combo Hai đủ dùng cả mùa hè, Combo Ba siêu tiết kiệm cho cả nhà.",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
