import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_snver": "Cùng dòng Beauty Visage: Ốc Sên phục hồi, Vitamin C dưỡng sáng, Retinol làm mịn da.",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
