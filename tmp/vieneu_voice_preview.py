# -*- coding: utf-8 -*-
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

from vieneu import Vieneu


sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tmp" / "voice_previews"
OUT.mkdir(parents=True, exist_ok=True)

TEXT = (
    "Đây là bản test giọng cho video sản phẩm. "
    "Mình sẽ đọc tự nhiên, rõ lời, và giữ nhịp vừa phải."
)


def slug(text: str) -> str:
    value = re.sub(r"[^0-9A-Za-z]+", "_", text.strip())
    return value.strip("_").lower() or "voice"


def main() -> int:
    tts = Vieneu()
    rows = []
    for label, voice_id in tts.list_preset_voices():
        audio = tts.infer(
            TEXT,
            voice=voice_id,
            emotion="cheerful",
            temperature=0.8,
            top_k=25,
            top_p=0.95,
            repetition_penalty=1.2,
        )
        out_path = OUT / f"{slug(voice_id)}.wav"
        tts.save(audio, str(out_path))
        duration = len(audio) / tts.sample_rate if tts.sample_rate else 0
        rows.append(
            {
                "voice_id": voice_id,
                "label": label,
                "path": str(out_path),
                "duration_seconds": round(duration, 2),
                "chars_per_second": round(len(TEXT) / duration, 1) if duration else 0,
            }
        )
        print(f"SAVE {voice_id}: {duration:.2f}s -> {out_path}", flush=True)

    index_path = OUT / "index.json"
    index_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"INDEX {index_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
