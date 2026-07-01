import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
t = "Những góc khuất quanh tủ bếp lại thường xuyên xuất hiện kiến, gián."
v.save(v.infer(t), os.path.join(out, "vo_hyg.wav"))
print("DONE vo_hyg", flush=True)
