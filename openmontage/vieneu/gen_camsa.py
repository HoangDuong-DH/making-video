from vieneu import Vieneu
v = Vieneu()
text = ("Tối đến, gián kiến lại kéo về khe tủ bếp? "
        "Mà xịt thuốc độc hại ngay chỗ con chơi thì thật ngại. "
        "Đã có Xịt Tinh Dầu Cam Sả, nhà Tinh Dầu Sả Chanh: "
        "hương cam sả tươi mát khiến gián, kiến tự tránh xa. "
        "Xua đuổi bằng hương, hoàn toàn không phải thuốc diệt. "
        "Lại khử sạch mùi tanh cá, dầu mỡ, cho căn bếp luôn thơm mát. "
        "Thành phần tự nhiên, an toàn cho bé và cả nhà. "
        "Tám mùi hương, mỗi mùi một công dụng riêng. "
        "Chỉ từ chín mươi bảy nghìn đồng, miễn phí vận chuyển. Thử ngay hôm nay nhé!")
audio = v.infer(text)
v.save(audio, r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\vieneu_camsa.wav")
print("VIENEU CAMSA DONE")
