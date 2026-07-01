import sys
print("Loading VieNeu-TTS (v3 Turbo, CPU/ONNX)...", flush=True)
from vieneu import Vieneu
v = Vieneu()
try:
    print("Preset voices:", v.list_preset_voices(), flush=True)
except Exception as e:
    print("list voices err:", e, flush=True)
text = "Đã có xịt tinh dầu Sả Chanh, gốc thực vật, khử mùi tanh, thơm mát, an toàn cho bé và cả nhà. Chỉ từ chín mươi bảy nghìn đồng, freeship, thêm vào giỏ ngay nhé!"
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\voices\vieneu_default.wav"
print("Generating...", flush=True)
audio = v.infer(text)
v.save(audio, out)
print("DONE saved:", out, flush=True)
