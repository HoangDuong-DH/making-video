from vieneu import Vieneu
v = Vieneu()
text = ("Lông tay, lông chân khiến bạn ngại diện đồ? "
        "Cạo với wax thì đau rát, lại thâm da! "
        "Đã có Kem Tẩy Lông Velvet Sensitive: chỉ mười phút, lông sạch bong, da mịn như nhung, không hề đau rát! "
        "Dịu nhẹ cho cả làn da nhạy cảm. "
        "Bốn phẩy bảy sao, hơn năm trăm khách đã mua, chính hãng Nga! "
        "Hôm nay giảm sốc năm mươi phần trăm, chỉ còn một trăm mười tám nghìn, lại freeship! "
        "Số lượng có hạn, nhanh tay bấm mua ngay nhé!")
audio = v.infer(text)
v.save(audio, r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\vieneu_velvet2.wav")
print("VIENEU VELVET2 DONE")
