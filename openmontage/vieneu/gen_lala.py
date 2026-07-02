# -*- coding: utf-8 -*-
# VO LALALA Baby — sách vải ehon Opposites, 7 câu khớp 7 beat, 48kHz, Trúc Ly cheerful (pattern gen_alovo2).
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import numpy as np
from vieneu import Vieneu
v = Vieneu()
SR = v.sample_rate
print("sr", SR, flush=True)
VOICE = "Trúc Ly"
lines = {
 "lvo1_hero":  "Món quà đầu đời mình ưng nhất cho bé là cuốn sách vải ehon song ngữ của La La La Baby, bé chơi mà học luôn.",
 "lvo2_pain":  "Hồi trước cứ lo bé mê màn hình sớm, mua đồ chơi thì vài hôm là chán, lại sợ chất liệu không an toàn.",
 "lvo3_value": "Cuốn này vải mềm có giấy sột soạt cho bé nghe, màu tương phản cho bé tập nhìn, kèm teether cho bé gặm nướu.",
 "lvo4_chips": "Chủ đề đối lập giúp bé làm quen khái niệm ngược nhau, từ vựng song ngữ Việt Anh, thêm cảm xúc và màu sắc.",
 "lvo5_combo": "Nhà nào muốn đủ bộ thì có thêm chủ đề ú òa và mẹ với bé, mua nguyên set tiết kiệm hơn mua lẻ.",
 "lvo6_trust": "Sách của La La La Baby làm tại Việt Nam, vải an toàn cho bé gặm, bẩn thì bỏ máy giặt là xong.",
 "lvo7_cta":   "Đầy tháng thôi nôi sắp tới tặng bé một cuốn là ý nghĩa lắm, ưu đãi set có hạn, ghé giỏ hàng nha các mẹ.",
}
def trim_sil(a, thr_ratio=0.02, pad=int(0.05*SR)):
    a = np.asarray(a, dtype=np.float32)
    if a.size==0: return a
    amp=np.abs(a); thr=max(1e-4, amp.max()*thr_ratio); idx=np.where(amp>thr)[0]
    if idx.size==0: return a
    return a[max(0,idx[0]-pad):min(len(a),idx[-1]+pad)]
from pathlib import Path as _P
out = str(_P(__file__).resolve().parents[1] / "remotion-composer" / "public")
report=[]
for n,t in lines.items():
    nchar=len(t); best=None
    for attempt in range(4):
        a=v.infer(t, voice=VOICE, emotion="cheerful", temperature=0.8, top_k=25, top_p=0.95, repetition_penalty=1.2)
        a=trim_sil(a); dur=len(a)/SR; cps=nchar/dur if dur>0 else 0; score=abs(cps-14)
        print(f"  {n} try{attempt}: {dur:.2f}s {cps:.1f}c/s", flush=True)
        if best is None or score<best[3]: best=(a,dur,cps,score)
        if 11.0<=cps<=17.0: break
    v.save(best[0], os.path.join(out, n+".wav"))
    flag="OK" if 10.0<=best[2]<=18.0 else "WARN"; report.append((n,best[1],best[2],flag))
    print(f"SAVE {n} {best[1]:.2f}s {best[2]:.1f}c/s [{flag}]", flush=True)
print("RESULT:", "ALL PASS" if all(r[3]=="OK" for r in report) else "WARN", flush=True)
print("DONE", flush=True)
