# -*- coding: utf-8 -*-
# Chẩn đoán sample-rate: tìm SR thật của VieNeu, so v.save vs sf.write(24000).
import sys, io, inspect, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu
import soundfile as sf, numpy as np

v = Vieneu()
# inspect attributes for sample rate
for attr in ["sr", "sample_rate", "sampling_rate", "SR", "output_sr", "hop", "config"]:
    if hasattr(v, attr):
        print("v.%s = %r" % (attr, getattr(v, attr)), flush=True)
# print save() source
try:
    print("--- save() source ---", flush=True)
    print(inspect.getsource(v.save), flush=True)
except Exception as e:
    print("no save src:", e, flush=True)

# generate one line, save both ways
t = "Một lọ gộp tới năm dưỡng chất, đỡ phải dùng nhiều serum lẻ."
a = v.infer(t, voice="Trúc Ly", emotion="cheerful", temperature=0.8, top_k=25, top_p=0.95, repetition_penalty=1.2)
a = np.asarray(a, dtype=np.float32)
print("samples:", len(a), flush=True)
out = r"C:\Users\Admin\AppData\Local\Temp\claude\D--Pixelle-Video-0-1-15\21ec5493-7a4a-491c-8a8e-2fc61433309c\scratchpad\serum"
# library save
v.save(a, os.path.join(out, "diag_libsave.wav"))
info = sf.info(os.path.join(out, "diag_libsave.wav"))
print("LIB save -> sr=%d, dur=%.2fs" % (info.samplerate, info.frames/info.samplerate), flush=True)
# sf.write 24000
sf.write(os.path.join(out, "diag_sf24000.wav"), a, 24000)
info2 = sf.info(os.path.join(out, "diag_sf24000.wav"))
print("sf 24000 -> sr=%d, dur=%.2fs" % (info2.samplerate, info2.frames/info2.samplerate), flush=True)
print("DONE", flush=True)
