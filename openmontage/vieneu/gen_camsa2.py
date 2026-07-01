from vieneu import Vieneu
v = Vieneu()
text = ("Tối đến, gián với kiến lại kéo về khe tủ bếp. "
        "Mà bếp là nơi cả nhà mình ăn uống, ai cũng ngại xịt hoá chất nồng nặc ở đó. "
        "Đã có Xịt Tinh Dầu Cam Sả, của nhà Tinh Dầu Sả Chanh. "
        "Hương cam sả tươi mát khiến gián, kiến tự tránh xa. "
        "Xua đuổi bằng hương, chứ không phải thuốc diệt côn trùng. "
        "Chỉ cần xịt nhẹ quanh bếp, hương thơm lan toả, lại khử sạch mùi tanh cá và dầu mỡ. "
        "Thành phần thực vật, dịu nhẹ, an toàn cho bé và cả nhà. "
        "Tám mùi hương, mỗi mùi một công dụng riêng. "
        "Năm sao, gốc thực vật, miễn phí vận chuyển. "
        "Thêm vào giỏ, thử ngay hôm nay nhé!")
audio = v.infer(text)
v.save(audio, r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\vieneu_camsa2.wav")
print("VIENEU CAMSA2 DONE")
