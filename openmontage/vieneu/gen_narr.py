import os
from vieneu import Vieneu

v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_n1": "Gián, kiến lại kéo ra bếp mỗi tối?",
    "vo_n2": "Mà bạn ngại xịt hoá chất ngay trong gian bếp nhà mình.",
    "vo_n3": "Đã có Xịt Tinh Dầu Sả Chanh.",
    "vo_n4": "Được chiết xuất từ tinh dầu sả chanh thiên nhiên.",
    "vo_n5": "Xua đuổi côn trùng bằng chính đặc tính của tinh dầu thiên nhiên.",
    "vo_n6": "Công thức dịu nhẹ nhờ cồn thực phẩm. Vẫn khử sạch mùi tanh và mùi dầu mỡ.",
    "vo_n7": "An toàn để xịt quanh bé yêu và cả gia đình.",
    "vo_n8": "Tám sự lựa chọn, mỗi loại một công dụng và một mùi hương riêng.",
    "vo_n9": "Cam kết hàng chính hãng, miễn phí vận chuyển, hoàn tiền trong mười bốn ngày. Đặt ngay hôm nay!",
}
for name, text in lines.items():
    v.save(v.infer(text), os.path.join(out, name + ".wav"))
    print("OK", name, flush=True)
print("ALL DONE", flush=True)
