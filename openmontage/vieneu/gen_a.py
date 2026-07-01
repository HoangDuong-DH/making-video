from vieneu import Vieneu
v = Vieneu()
text = ("Tối nào gián, kiến cũng kéo tới khe tủ bếp? "
        "Mà xịt thuốc diệt độc hại ngay chỗ con chơi, thì thật sự ngại. "
        "Đã có Tinh Dầu Sả Chanh: hương sả khiến gián, kiến tránh xa. "
        "Xua đuổi bằng hương, không phải thuốc diệt. "
        "Lại khử sạch mùi tanh cá, dầu mỡ, cho bếp thơm mát. "
        "Gốc thực vật, an toàn cho bé và cả nhà. Tám mùi, mỗi mùi một công dụng. "
        "Chỉ từ chín mươi bảy nghìn đồng, miễn phí vận chuyển, thử ngay nhé!")
audio = v.infer(text)
v.save(audio, r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\vieneu_A.wav")
print("VIENEU A DONE")
