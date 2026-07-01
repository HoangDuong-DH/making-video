# -*- coding: utf-8 -*-
# Re-gen 2 câu clone bị loop (23s) với temp thấp + chống lặp mạnh; pick lần ngắn nhất trong 3 thử.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from vieneu import Vieneu
import soundfile as sf

REF = r"D:\KOC-Video-Studio\openmontage\vieneu\ref\reviewer.wav"
v = Vieneu()
lines = {
    "rvo2_relate": "Cạo thì rát với thâm, wax thì đau, kem thường lại châm chích nữa!",
    "rvo5_cta":    "Hàng Nga chính hãng, đổi trả mười lăm ngày, bấm giỏ hàng mua liền nha!",
}
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
SR = 24000
for n, t in lines.items():
    best = None
    for attempt in range(3):
        a = v.infer(t, ref_audio=REF, emotion="cheerful", temperature=0.68, top_k=20,
                    top_p=0.9, repetition_penalty=1.4, max_new_frames=200)
        dur = len(a) / SR
        print(f"  {n} try{attempt}: {dur:.2f}s", flush=True)
        if best is None or dur < best[1]:
            best = (a, dur)
        if dur < 6.5:  # good enough, stop
            break
    v.save(best[0], os.path.join(out, n + ".wav"))
    print("OK", n, f"{best[1]:.2f}s", flush=True)
print("DONE", flush=True)
