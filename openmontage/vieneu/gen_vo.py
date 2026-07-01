import os
from vieneu import Vieneu

v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_hook": "Gián, kiến lại bò ra bếp? Mà ngại xịt hoá chất?",
    "vo_offer": "Giảm sốc năm mươi phần trăm! Chỉ chín mươi bảy nghìn đồng.",
    "vo_cta": "Đặt ngay hôm nay! Freeship toàn quốc.",
}
for name, text in lines.items():
    audio = v.infer(text)
    v.save(audio, os.path.join(out, name + ".wav"))
    print("OK", name, flush=True)
print("ALL DONE", flush=True)
