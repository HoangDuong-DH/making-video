from vieneu import Vieneu
v = Vieneu()
text = "Bàn ăn của bé, nơi con chơi và ăn mỗi ngày. Lau bằng hóa chất nồng ngay chỗ con chơi thì thật sự ngại. Đã có xịt tinh dầu Sả Chanh, gốc thực vật, khử mùi tanh, lau sạch, thơm mát dịu nhẹ. An toàn cho bé và cả nhà, yên tâm lau dọn cả khi con đang chơi. Chỉ từ chín mươi bảy nghìn đồng, freeship, thêm vào giỏ ngay hôm nay."
audio = v.infer(text)
v.save(audio, r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\vieneu_full.wav")
print("VIENEU DONE")
