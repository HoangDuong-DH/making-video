# -*- coding: utf-8 -*-
# Test giọng review NĂNG ĐỘNG: đổi sang voice nữ trẻ trung/tươi sáng + emotion + temperature
# (bản gen cũ gọi v.infer(text) trơn = giọng mặc định dịu dàng = flat).
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu

v = Vieneu()  # v3turbo
voices = v.list_preset_voices()
print("VOICES:", voices, flush=True)

pick = None
for label, vid in voices:
    if any(w in str(label) for w in ["trẻ trung", "tươi sáng"]):
        pick = vid
        if "trẻ trung" in str(label):
            break
pick = pick or getattr(v, "_default_voice", None)
print("PICKED VOICE:", pick, flush=True)

# colloquial spoken-review lines (á/nha/luôn) — not packaging copy
lines = {
    "vt_hook": "Trời ơi lông tay lông chân rậm rạp, mặc váy ngắn mà ngại ghê á!",
    "vt_demo": "Mình chỉ cần thoa kem lên, đợi mười phút rồi gạt nhẹ thôi, da sạch lông mịn luôn nha!",
}
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
for n, t in lines.items():
    try:
        a = v.infer(t, voice=pick, emotion="cheerful", temperature=0.9, top_k=30, top_p=0.95, repetition_penalty=1.25)
        mode = "cheerful+tuned"
    except Exception as e:
        print("fallback (emotion/param not accepted):", e, flush=True)
        try:
            a = v.infer(t, voice=pick)
            mode = "voice-only"
        except Exception as e2:
            print("fallback2:", e2, flush=True)
            a = v.infer(t)
            mode = "default"
    v.save(a, os.path.join(out, n + ".wav"))
    print("OK", n, mode, flush=True)
print("DONE", flush=True)
