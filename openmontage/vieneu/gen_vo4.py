import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
v.save(v.infer("Được chiết xuất từ tinh dầu sả chanh thiên nhiên."), os.path.join(out, "vo_n4.wav"))
print("OK vo_n4", flush=True)
