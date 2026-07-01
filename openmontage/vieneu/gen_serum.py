import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_s1": "Hầu hết serum Vitamin C đều phải tránh vùng mắt.",
    "vo_s2": "Vì quá gắt, dễ cay và châm chích vùng da mỏng manh.",
    "vo_s3": "Beauty Visage thì khác. Vitamin C dịu nhẹ, dùng được cả vùng mắt.",
    "vo_s4": "Hồi sức làn da xỉn màu, mệt mỏi sau những ngày thiếu ngủ.",
    "vo_s5": "Bộ ba hoạt chất vàng: làm sáng, cấp ẩm, và làm dịu làn da.",
    "vo_s6": "Gel mỏng nhẹ, thấm nhanh. Chỉ vài giọt, sáng và tối.",
    "vo_s7": "Tinh chất chính hãng, nhập khẩu từ Nga.",
    "vo_s8": "Beauty Visage. Vitamin C dịu nhẹ cho cả vùng mắt. Đặt ngay hôm nay!",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
