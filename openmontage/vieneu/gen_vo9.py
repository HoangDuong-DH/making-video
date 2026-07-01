import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
text = "Cam kết hàng chính hãng, miễn phí vận chuyển, hoàn tiền trong mười bốn ngày. Đặt ngay hôm nay!"
v.save(v.infer(text), os.path.join(out, "vo_n9.wav"))
print("OK vo_n9", flush=True)
