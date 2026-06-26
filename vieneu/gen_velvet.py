from vieneu import Vieneu
v = Vieneu()
text = ("Ngại diện đồ vì lông tay, lông chân? "
        "Mà tẩy lông kiểu cũ thì đau rát, lại dễ thâm. "
        "Đã có Kem Tẩy Lông Velvet Sensitive, dịu nhẹ cho cả làn da nhạy cảm. "
        "Chỉ cần thoa kem, đợi khoảng mười phút, rồi gạt nhẹ ngược chiều lông. "
        "Lông trôi đi, để lại làn da mịn màng, không đau rát. "
        "Chính hãng Nga, có tem phụ tiếng Việt, an tâm cho nách, chân, tay và bikini. "
        "Da mịn, tự tin diện đồ. Bấm thêm vào giỏ ngay hôm nay nhé!")
audio = v.infer(text)
v.save(audio, r"D:\OpenMontage\remotion-composer\public\vieneu_velvet.wav")
print("VIENEU VELVET DONE")
