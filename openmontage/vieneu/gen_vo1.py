# -*- coding: utf-8 -*-
# Thuyết minh cho video 1.mp4 (UGC review Bezzi Book — sách dán tái sử dụng cho bé). 4 đoạn khớp nhịp cắt cảnh.
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate
print("sr", SR, flush=True)
VOICE = "Trúc Ly"
# key = tên file; đặt vào cùng public/ (dùng chung với các VO khác)
lines = {
 "bz1": "Mách các mẹ một tip để được làm bà mẹ thư giãn nha. Em Bezzi Book này bé vừa chơi vừa học, mà mẹ thì rảnh cả buổi.",
 "bz2": "Hình in sắc nét, mỗi lần bóc miếng dán lại nghe tiếng sột soạt vui tai nên bé mê tít. Sách nhiều chủ đề khác nhau, hết trang này qua trang khác mà bé không thấy chán.",
 "bz3": "Mỗi cuốn đi kèm hai mặt miếng dán, dán rất chắc mà bóc ra dán lại được nhiều lần. Bé cứ ngồi ghép con vật, đồ vật, thời tiết, vừa chơi vừa học nhận biết.",
 "bz4": "Nhìn con chơi ngoan lại tập trung là mẹ nhẹ cả người. Mẹ nào đang tìm đồ chơi cho bé thì tham khảo em này nhé.",
}
def trim_sil(a, thr_ratio=0.02, pad=int(0.05*SR)):
    a = np.asarray(a, dtype=np.float32)
    if a.size == 0: return a
    amp = np.abs(a); thr = max(1e-4, amp.max()*thr_ratio); idx = np.where(amp > thr)[0]
    if idx.size == 0: return a
    return a[max(0, idx[0]-pad):min(len(a), idx[-1]+pad)]
from pathlib import Path as _P
out = str(_P(__file__).resolve().parents[1] / "remotion-composer" / "public")
report = []
for n, t in lines.items():
    nchar = len(t); best = None
    for attempt in range(4):
        a = v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.8, top_k=25, top_p=0.95, repetition_penalty=1.2)
        a = trim_sil(a); dur = len(a)/SR; cps = nchar/dur if dur > 0 else 0; score = abs(cps-14)
        print(f"  {n} try{attempt}: {dur:.2f}s {cps:.1f}c/s", flush=True)
        if best is None or score < best[3]: best = (a, dur, cps, score)
        if 11.0 <= cps <= 16.0: break
    v.save(best[0], os.path.join(out, n+".wav"))
    report.append((n, best[1]))
    print(f"SAVE {n} {best[1]:.2f}s", flush=True)
print("DURS:", " ".join(f"{n}={d:.2f}" for n, d in report), flush=True)
print("DONE", flush=True)
