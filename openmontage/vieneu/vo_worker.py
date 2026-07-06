# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def _trim_silence(audio: Any, sample_rate: int, thr_ratio: float = 0.02) -> np.ndarray:
    data = np.asarray(audio, dtype=np.float32)
    if data.size == 0:
        return data
    pad = int(0.05 * sample_rate)
    amp = np.abs(data)
    threshold = max(1e-4, float(amp.max()) * thr_ratio)
    indices = np.where(amp > threshold)[0]
    if indices.size == 0:
        return data
    return data[max(0, int(indices[0]) - pad) : min(len(data), int(indices[-1]) + pad)]


def _resample_linear(audio: np.ndarray, source_rate: int, target_rate: int) -> np.ndarray:
    if source_rate == target_rate or audio.size == 0:
        return audio.astype(np.float32)
    duration = len(audio) / float(source_rate)
    target_len = max(1, int(round(duration * target_rate)))
    old_x = np.linspace(0.0, duration, num=len(audio), endpoint=False)
    new_x = np.linspace(0.0, duration, num=target_len, endpoint=False)
    return np.interp(new_x, old_x, audio).astype(np.float32)


def _save_wav(path: Path, audio: np.ndarray, sample_rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    import soundfile as sf

    sf.write(str(path), audio, sample_rate)


def _load_vieneu():
    from vieneu import Vieneu

    return Vieneu()


def list_voices() -> int:
    engine = _load_vieneu()
    voices = engine.list_preset_voices()
    print(json.dumps(voices, ensure_ascii=False), flush=True)
    return 0


def run_job(job_path: Path) -> int:
    job = json.loads(job_path.read_text(encoding="utf-8"))
    engine = _load_vieneu()
    source_rate = int(getattr(engine, "sample_rate", job.get("sample_rate", 48000)))
    target_rate = int(job.get("sample_rate", 48000))
    voice = job["voice"]
    emotion = job.get("emotion", "cheerful")
    output_lines: list[dict[str, Any]] = []

    for line in job.get("lines", []):
        line_id = str(line["id"])
        text = str(line["text"])
        best: tuple[np.ndarray, float, float, float] | None = None
        for _attempt in range(4):
            audio = engine.infer(
                text,
                voice=voice,
                emotion=emotion,
                temperature=0.8,
                top_k=25,
                top_p=0.95,
                repetition_penalty=1.2,
            )
            trimmed = _trim_silence(audio, source_rate)
            duration = len(trimmed) / float(source_rate) if source_rate else 0.0
            cps = len(text) / duration if duration > 0 else 0.0
            score = abs(cps - 14.0)
            if best is None or score < best[3]:
                best = (trimmed, duration, cps, score)
            if 11.0 <= cps <= 17.0:
                break
        assert best is not None
        resampled = _resample_linear(best[0], source_rate, target_rate)
        wav_path = Path(line["wav_path"])
        _save_wav(wav_path, resampled, target_rate)
        duration_s = len(resampled) / float(target_rate) if target_rate else best[1]
        output_lines.append(
            {
                "id": line_id,
                "wav_path": str(wav_path),
                "duration_s": duration_s,
                "cps": best[2],
                "sample_rate": target_rate,
            }
        )

    result = {"ok": True, "lines": output_lines}
    result_path = Path(job["result_path"])
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generic VieNeu voiceover worker.")
    parser.add_argument("--list-voices", action="store_true")
    parser.add_argument("--job")
    args = parser.parse_args()
    if args.list_voices:
        return list_voices()
    if not args.job:
        parser.error("--job is required unless --list-voices is used")
    return run_job(Path(args.job))


if __name__ == "__main__":
    raise SystemExit(main())
