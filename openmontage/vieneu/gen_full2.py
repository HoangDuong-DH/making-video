from vieneu import Vieneu
v = Vieneu()
text = ("Bàn ăn của bé, nơi con vui chơi và ăn uống mỗi ngày. "
        "Nhưng bếp vừa nấu cá, nấu hải sản xong, mùi tanh cứ ám khắp nhà. "
        "Mà lau bằng hóa chất nồng, ngay chỗ con chơi con ăn, thì thật sự ngại. "
        "Đã có xịt tinh dầu Sả Chanh, chiết xuất gốc thực vật, khử mùi tanh, lau sạch bếp, thơm mát dịu nhẹ. "
        "Tinh dầu sả chanh tự nhiên, không để lại hóa chất, không gây kích ứng. "
        "Yên tâm lau dọn ngay cả khi con đang vui chơi, an toàn cho bé và cả nhà. "
        "Chỉ từ chín mươi bảy nghìn đồng, miễn phí vận chuyển, thêm vào giỏ ngay hôm nay nhé!")
audio = v.infer(text)
v.save(audio, r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\vieneu_full.wav")
print("VIENEU DONE")
