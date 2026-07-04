# -*- coding: utf-8 -*-
"""Generate VieNeu voiceover segments for the toy demo video."""
import io
import os
import sys
from pathlib import Path

import numpy as np
from vieneu import Vieneu

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

v = Vieneu()
SR = v.sample_rate
VOICE = "Trúc Ly"

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "incoming" / "toy_vo_sync"
OUT.mkdir(parents=True, exist_ok=True)

LINES = {
    "toy_01": "Đồ chơi sơ sinh nên đơn giản, màu rõ, để bé dễ nhìn và dễ tương tác.",
    "toy_02": "Đầu tiên là bóng vải đa sắc, mềm tay, có thể treo nôi hoặc xe đẩy.",
    "toy_03": "Bé sơ sinh tới ba tháng, mẹ ưu tiên bóng đen trắng tương phản cao.",
    "toy_04": "Từ ba tới sáu tháng, thêm màu đỏ để bé dễ dõi mắt hơn.",
    "toy_05": "Từ sáu tới mười hai tháng, chọn bản nhiều màu cho bé nhìn vui hơn.",
    "toy_06": "Bóng có chút chít và lục lạc, lắc nhẹ là bé nghe thấy âm thanh nhỏ.",
    "toy_07": "Phần tiếp theo là thẻ kích thích thị giác zig zag cho bé tập nhìn theo tháng tuổi.",
    "toy_08": "Phân loại một là đen trắng, hình to, nét rõ, ít chi tiết nên bé không bị rối mắt.",
    "toy_09": "Phân loại hai thêm màu đỏ, hợp giai đoạn ba tới sáu tháng.",
    "toy_10": "Chất liệu giấy cán mờ, màu tương phản rõ, cầm lên nhìn rất dễ thương.",
    "toy_11": "Phân loại ba là bản màu sắc, có con vật, hoa lá và đồ vật quen thuộc.",
    "toy_12": "Mỗi mặt có chín hình, nhiều họa tiết zig zag và màu tương phản để bé nhìn lâu hơn.",
    "toy_13": "Trải ra là thành góc chơi nhỏ cho bé nằm sấp, quan sát và tập trung mỗi ngày.",
    "toy_14": "Mẹ chọn đúng loại theo tháng tuổi là bé chơi được lâu và hứng thú hơn nha.",
}


def trim_silence(audio, thr_ratio=0.02, pad_seconds=0.05):
    data = np.asarray(audio, dtype=np.float32)
    if data.size == 0:
        return data
    amp = np.abs(data)
    threshold = max(1e-4, amp.max() * thr_ratio)
    idx = np.where(amp > threshold)[0]
    if idx.size == 0:
        return data
    pad = int(pad_seconds * SR)
    return data[max(0, idx[0] - pad):min(len(data), idx[-1] + pad)]


print(f"sample_rate={SR}", flush=True)
for name, text in LINES.items():
    best = None
    for attempt in range(4):
        audio = v.infer(
            text,
            voice=VOICE,
            emotion="cheerful",
            temperature=0.8,
            top_k=25,
            top_p=0.95,
            repetition_penalty=1.2,
        )
        audio = trim_silence(audio)
        dur = len(audio) / SR
        cps = len(text) / dur if dur else 0
        score = abs(cps - 14)
        print(f"{name} try{attempt}: {dur:.2f}s {cps:.1f}c/s", flush=True)
        if best is None or score < best[3]:
            best = (audio, dur, cps, score)
        if 11.0 <= cps <= 17.0:
            break
    output = OUT / f"{name}.wav"
    v.save(best[0], str(output))
    print(f"SAVE {output} {best[1]:.2f}s {best[2]:.1f}c/s", flush=True)

print("DONE", flush=True)
