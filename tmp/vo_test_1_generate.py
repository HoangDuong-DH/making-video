# -*- coding: utf-8 -*-
from __future__ import annotations

import io
from pathlib import Path
import sys

import numpy as np
from vieneu import Vieneu


sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tmp" / "vo_test_1_audio"
OUT.mkdir(parents=True, exist_ok=True)

VIDEO_DURATION_MS = 41587
VOICE = "Trúc Ly"
LINES = (
    ("line_1", 350, 5600, "La la la baby, sách bóc dán nhìn là bé muốn mở ngay."),
    ("line_2", 7100, 5400, "Hình in rõ, bóc ra nghe sột soạt vui tai, rất hợp để bé khám phá."),
    ("line_3", 14000, 5600, "Mỗi trang có nhiều chủ đề, bé vừa nhìn hình vừa tập nhận biết đồ vật."),
    ("line_4", 21000, 5400, "Miếng dán bám chắc, gỡ ra dán lại vẫn dễ, tay nhỏ cũng thao tác được."),
    ("line_5", 27900, 5400, "Bé ghép quần áo, gọi tên màu sắc, rồi tự chọn món mình thích."),
    ("line_6", 34600, 5200, "Cuốn này hợp cho lúc ba mẹ chơi cùng con ở nhà, nhẹ nhàng mà vui."),
)


def trim_silence(audio: np.ndarray, sample_rate: int, thr_ratio: float = 0.02) -> np.ndarray:
    data = np.asarray(audio, dtype=np.float32)
    if data.size == 0:
        return data
    amp = np.abs(data)
    threshold = max(1e-4, float(amp.max()) * thr_ratio)
    idx = np.where(amp > threshold)[0]
    if idx.size == 0:
        return data
    pad = int(0.04 * sample_rate)
    return data[max(0, int(idx[0]) - pad):min(len(data), int(idx[-1]) + pad)]


def fit_to_slot(audio: np.ndarray, sample_rate: int, max_ms: int) -> np.ndarray:
    max_samples = int(sample_rate * max_ms / 1000)
    if len(audio) <= max_samples:
        return audio
    clipped = np.array(audio[:max_samples], dtype=np.float32)
    fade = min(int(sample_rate * 0.06), len(clipped))
    if fade > 0:
        clipped[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return clipped


def overlay(base: np.ndarray, audio: np.ndarray, start_ms: int, sample_rate: int) -> None:
    start = int(sample_rate * start_ms / 1000)
    end = min(len(base), start + len(audio))
    if end > start:
        base[start:end] += audio[:end - start]


def main() -> int:
    v = Vieneu()
    sample_rate = int(v.sample_rate)
    print(f"sample_rate={sample_rate}", flush=True)

    full = np.zeros(int(sample_rate * VIDEO_DURATION_MS / 1000), dtype=np.float32)
    report = []
    for line_id, start_ms, max_ms, text in LINES:
        best = None
        for attempt in range(4):
            audio = v.infer(
                text,
                voice=VOICE,
                emotion="cheerful",
                temperature=0.78,
                top_k=25,
                top_p=0.95,
                repetition_penalty=1.2,
            )
            audio = trim_silence(audio, sample_rate)
            duration = len(audio) / sample_rate
            cps = len(text) / duration if duration else 0
            score = abs(cps - 14)
            if best is None or score < best[3]:
                best = (audio, duration, cps, score)
            print(f"{line_id} try{attempt}: {duration:.2f}s {cps:.1f}c/s", flush=True)
            if 11.0 <= cps <= 17.0 and duration * 1000 <= max_ms:
                break

        assert best is not None
        fitted = fit_to_slot(best[0], sample_rate, max_ms)
        overlay(full, fitted, start_ms, sample_rate)
        segment_path = OUT / f"{line_id}.wav"
        v.save(fitted, str(segment_path))
        fitted_duration = len(fitted) / sample_rate
        report.append((line_id, start_ms, fitted_duration, best[2], segment_path))
        print(
            f"SAVE {line_id} start={start_ms}ms dur={fitted_duration:.2f}s cps={best[2]:.1f}",
            flush=True,
        )

    peak = float(np.max(np.abs(full))) if full.size else 0.0
    if peak > 0:
        full = full / peak * 0.72

    final_path = OUT / "vo_1mp4_test.wav"
    v.save(full, str(final_path))
    print(f"FINAL {final_path}", flush=True)
    for item in report:
        print(f"REPORT {item[0]} start={item[1]} dur={item[2]:.2f}s cps={item[3]:.1f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
