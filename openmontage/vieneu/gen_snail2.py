import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_sa1": "Da sau mụn, hàng rào suy yếu. Da khô sần, thiếu nước, xỉn màu, rất cần được phục hồi.",
    "vo_sa2": "Serum Ốc Sên Nga Beauty Visage. Tinh chất ốc sên cô đặc, cấp ẩm chuyên sâu, làm dịu và phục hồi làn da.",
    "vo_sa3": "Tinh chất ốc sên kết hợp peptide, chiết xuất bưởi và dầu hoa cam. Không cồn, không paraben, không silicon.",
    "vo_sa4": "Chỉ ba bước mỗi ngày: làm sạch, thoa vài giọt serum, rồi vỗ nhẹ cho thấm. Dùng đều sáng và tối.",
    "vo_sa5": "Chất lượng Nga, nhập khẩu chính ngạch, có tem phụ tiếng Việt. Thành phần dịu lành cho da nhạy cảm.",
    "vo_sa6": "Khách hàng chia sẻ: serum mỏng nhẹ, thấm nhanh, da mềm mượt và căng bóng hơn mỗi ngày.",
    "vo_sa7": "Beauty Visage Ốc Sên, chính hãng Nga. Miễn phí ship, đổi trả mười lăm ngày. Đặt mua ngay hôm nay!",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
