import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_sn1": "Da khô ráp, bong tróc, lúc nào cũng mệt mỏi?",
    "vo_sn2": "Hàng rào da yếu, da sau mụn nhạy cảm, sợ cả serum quá gắt?",
    "vo_sn3": "Đã có Serum Ốc Sên Nga. Dịu nhẹ, phục hồi cho cả da nhạy cảm.",
    "vo_sn4": "Dịch nhầy ốc sên làm dịu, nuôi dưỡng, trả lại làn da căng bóng mịn màng.",
    "vo_sn5": "Tinh chất ốc sên cô đặc cùng dưỡng chất thiên nhiên lành tính.",
    "vo_sn6": "Giọt vàng mỏng nhẹ, thấm nhanh. Không paraben, không silicon.",
    "vo_sn7": "Tinh chất chính hãng, nhập khẩu từ Nga.",
    "vo_sncb": "Chọn đúng nhu cầu da. Combo Hai phục hồi đủ liệu trình, hoặc Combo Ba trọn bộ chăm da sáng tối.",
    "vo_sn8": "Beauty Visage. Phục hồi dịu nhẹ cho làn da khoẻ đẹp. Đặt ngay hôm nay!",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
