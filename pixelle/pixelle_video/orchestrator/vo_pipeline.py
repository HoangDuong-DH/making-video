from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
import unicodedata
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from pixelle_video.services import compliance


VoiceListProvider = Callable[[], Sequence[Any]]
VoWorker = Callable[[dict[str, Any]], Mapping[str, Any]]

FPS = 30
VO_OFFSET_FRAMES = 6
VO_PAD_FRAMES = 24
MIN_TOTAL_FRAMES = 30 * FPS


def _gate(code: str, message: str, **extra: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "code": code,
        "severity": "blocking",
        "status": "pending",
        "message": message,
    }
    payload.update(extra)
    return payload


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _append_jsonl(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n")


def _normalize(value: Any) -> str:
    text = str(value or "").strip().lower()
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def _voice_names(raw_voices: Sequence[Any]) -> list[str]:
    names: list[str] = []
    for item in raw_voices:
        if isinstance(item, str):
            names.append(item)
        elif isinstance(item, Sequence) and item:
            names.extend(str(part) for part in item if part)
        elif isinstance(item, Mapping):
            for key in ("name", "label", "id", "voice_name"):
                if item.get(key):
                    names.append(str(item[key]))
    return names


def _voice_config(category_profile: Mapping[str, Any]) -> dict[str, str]:
    persona = category_profile.get("voice_persona")
    default = persona.get("default") if isinstance(persona, Mapping) else None
    if not isinstance(default, Mapping):
        return {}
    return {
        "voice_name": str(default.get("voice_name", "")).strip(),
        "emotion": str(default.get("emotion", "cheerful")).strip() or "cheerful",
    }


def _voiceover_lines(native_data: Mapping[str, Any]) -> list[dict[str, Any]]:
    lines = native_data.get("voiceover_lines")
    if not isinstance(lines, list):
        lines = []
        beats = native_data.get("beats")
        if isinstance(beats, list):
            for beat_index, beat in enumerate(beats):
                if not isinstance(beat, Mapping):
                    continue
                for line in beat.get("voiceover_lines", []) or []:
                    if isinstance(line, str):
                        lines.append(
                            {
                                "id": f"vo{len(lines) + 1}",
                                "beat_index": beat_index,
                                "text": line,
                            }
                        )
                    elif isinstance(line, Mapping):
                        lines.append({**line, "beat_index": line.get("beat_index", beat_index)})
    normalized: list[dict[str, Any]] = []
    for index, line in enumerate(lines):
        if not isinstance(line, Mapping):
            continue
        text = str(line.get("text", "")).strip()
        if not text:
            continue
        normalized.append(
            {
                "id": str(line.get("id") or f"vo{index + 1}"),
                "beat_index": int(line.get("beat_index", index)),
                "text": text,
            }
        )
    return normalized


def _cache_key(text: str, voice_name: str, emotion: str) -> str:
    payload = json.dumps(
        {"text": text, "voice": voice_name, "emotion": emotion},
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _public_dir(root: Path) -> Path:
    return Path(root) / "openmontage" / "remotion-composer" / "public"


def _cache_path(root: Path) -> Path:
    return Path(root) / "pixelle" / "runs" / "vo_cache.jsonl"


def _load_cache(root: Path) -> dict[str, dict[str, Any]]:
    path = _cache_path(root)
    if not path.exists():
        return {}
    cache: dict[str, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        key = str(item.get("cache_key", ""))
        wav_path = Path(str(item.get("wav_path", "")))
        if key and wav_path.exists():
            cache[key] = dict(item)
    return cache


def _default_python(root: Path) -> Path:
    vieneu_root = Path(root) / "openmontage" / "vieneu"
    win_python = vieneu_root / ".venv" / "Scripts" / "python.exe"
    if win_python.exists():
        return win_python
    posix_python = vieneu_root / ".venv" / "bin" / "python"
    return posix_python if posix_python.exists() else Path(sys.executable)


def _worker_script(root: Path) -> Path:
    return Path(root) / "openmontage" / "vieneu" / "vo_worker.py"


def list_vieneu_voices(root: Path, *, timeout_s: int = 120) -> list[str]:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run(
        [str(_default_python(root)), str(_worker_script(root)), "--list-voices"],
        cwd=str(Path(root) / "openmontage" / "vieneu"),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout_s,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-800:] or result.stdout[-800:])
    payload = json.loads(result.stdout[result.stdout.index("[") :])
    return _voice_names(payload)


def run_vieneu_worker(job: dict[str, Any], *, timeout_s: int = 600) -> Mapping[str, Any]:
    job_path = Path(job["job_path"])
    result_path = Path(job["result_path"])
    _write_json(job_path, job)
    root = Path(job["root"])
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run(
        [str(_default_python(root)), str(_worker_script(root)), "--job", str(job_path)],
        cwd=str(Path(root) / "openmontage" / "vieneu"),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout_s,
        check=False,
    )
    if result.returncode != 0:
        return {"ok": False, "error": result.stderr[-1000:] or result.stdout[-1000:]}
    if not result_path.exists():
        return {"ok": False, "error": "worker did not write result.json"}
    return json.loads(result_path.read_text(encoding="utf-8"))


def _compliance_gate(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any] | None:
    spec = {"shots": [{"caption": str(line["text"])} for line in lines], "cta": {}}
    result = compliance.check(spec)
    if result["ok"]:
        return None
    return _gate(
        "VO_COMPLIANCE_BLOCKED",
        "Voiceover text violates deterministic compliance floor.",
        errors=list(result.get("errors", [])),
        warnings=list(result.get("warnings", [])),
    )


def _line_result_map(worker_result: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    return {
        str(line.get("id")): line
        for line in worker_result.get("lines", [])
        if isinstance(line, Mapping) and line.get("id")
    }


def _apply_voiceover(native_data: Mapping[str, Any], manifest_lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    data = deepcopy(dict(native_data))
    beats = data.setdefault("beats", [])
    if not isinstance(beats, list):
        data["beats"] = []
        beats = data["beats"]
    for line in manifest_lines:
        beat_index = int(line.get("beat_index", 0))
        if beat_index < 0 or beat_index >= len(beats) or not isinstance(beats[beat_index], dict):
            continue
        beat = beats[beat_index]
        duration_s = float(line.get("duration_s", 0.0))
        required = int(math.ceil(duration_s * FPS)) + VO_OFFSET_FRAMES + VO_PAD_FRAMES
        beat["dur"] = max(int(beat.get("dur", 0) or 0), required)
        beat["vos"] = [{"src": line["src"], "offset": VO_OFFSET_FRAMES}]
    total = sum(int(beat.get("dur", 0) or 0) for beat in beats if isinstance(beat, Mapping))
    if beats and total < MIN_TOTAL_FRAMES and isinstance(beats[-1], dict):
        beats[-1]["dur"] = int(beats[-1].get("dur", 0) or 0) + (MIN_TOTAL_FRAMES - total)
    return data


def process_voiceover(
    *,
    root: Path,
    product_id: str,
    native_data: Mapping[str, Any],
    category_profile: Mapping[str, Any],
    run_dir: Path,
    list_voices: VoiceListProvider | None = None,
    worker: VoWorker | None = None,
) -> dict[str, Any]:
    root = Path(root)
    run_dir = Path(run_dir)
    lines = _voiceover_lines(native_data)
    if not lines:
        return {
            "status": "skipped",
            "native_data": dict(native_data),
            "manifest": {"status": "skipped", "lines": []},
            "human_gates": [],
        }

    voice = _voice_config(category_profile)
    voice_name = voice.get("voice_name", "")
    emotion = voice.get("emotion", "cheerful")
    try:
        voices = _voice_names(list_voices() if list_voices else list_vieneu_voices(root))
    except Exception as exc:
        return {
            "status": "blocked",
            "native_data": dict(native_data),
            "manifest": {"status": "blocked", "lines": []},
            "human_gates": [
                _gate(
                    "VOICE_UNVERIFIED",
                    "Could not verify VieNeu voice list.",
                    detail=str(exc),
                    voice_name=voice_name,
                )
            ],
        }
    normalized_voices = {_normalize(item) for item in voices}
    if _normalize(voice_name) not in normalized_voices:
        return {
            "status": "blocked",
            "native_data": dict(native_data),
            "manifest": {"status": "blocked", "lines": []},
            "human_gates": [
                _gate(
                    "VOICE_UNVERIFIED",
                    "Configured voice is not available in VieNeu presets.",
                    voice_name=voice_name,
                    available_voices=voices,
                )
            ],
        }

    compliance_gate = _compliance_gate(lines)
    if compliance_gate:
        return {
            "status": "blocked",
            "native_data": dict(native_data),
            "manifest": {"status": "blocked", "lines": []},
            "human_gates": [compliance_gate],
        }

    public_dir = _public_dir(root)
    cache = _load_cache(root)
    manifest_lines: list[dict[str, Any]] = []
    missing_lines: list[dict[str, Any]] = []
    for index, line in enumerate(lines, start=1):
        key = _cache_key(str(line["text"]), voice_name, emotion)
        cached = cache.get(key)
        if cached:
            manifest_lines.append(
                {
                    **line,
                    "cache_key": key,
                    "cache_status": "cached",
                    "wav_path": cached["wav_path"],
                    "src": cached["src"],
                    "duration_s": cached["duration_s"],
                    "cps": cached.get("cps"),
                }
            )
            continue
        suffix = key[:8]
        wav_name = f"{product_id}_vo{index}_{suffix}.wav"
        missing_lines.append(
            {
                **line,
                "cache_key": key,
                "wav_path": str((public_dir / wav_name).resolve()),
                "src": wav_name,
            }
        )

    if missing_lines:
        job = {
            "root": str(root.resolve()),
            "job_path": str((run_dir / "vo_job.json").resolve()),
            "result_path": str((run_dir / "vo_worker_result.json").resolve()),
            "product_id": product_id,
            "voice": voice_name,
            "emotion": emotion,
            "sample_rate": 48000,
            "lines": [
                {
                    "id": line["id"],
                    "text": line["text"],
                    "wav_path": line["wav_path"],
                }
                for line in missing_lines
            ],
        }
        result = dict(worker(job) if worker else run_vieneu_worker(job))
        if not result.get("ok"):
            return {
                "status": "blocked",
                "native_data": dict(native_data),
                "manifest": {"status": "blocked", "lines": manifest_lines},
                "human_gates": [
                    _gate(
                        "VO_GENERATION_FAILED",
                        "VieNeu worker failed to generate voiceover.",
                        detail=str(result.get("error", "")),
                    )
                ],
            }
        results = _line_result_map(result)
        for line in missing_lines:
            generated = results.get(str(line["id"]))
            if not generated:
                return {
                    "status": "blocked",
                    "native_data": dict(native_data),
                    "manifest": {"status": "blocked", "lines": manifest_lines},
                    "human_gates": [
                        _gate(
                            "VO_GENERATION_FAILED",
                            "VieNeu worker did not return every requested line.",
                            missing_line_id=line["id"],
                        )
                    ],
                }
            enriched = {
                **line,
                "cache_status": "generated",
                "duration_s": float(generated.get("duration_s", 0.0)),
                "cps": generated.get("cps"),
            }
            manifest_lines.append(enriched)
            _append_jsonl(
                _cache_path(root),
                {
                    "cache_key": enriched["cache_key"],
                    "product_id": product_id,
                    "line_id": enriched["id"],
                    "voice": voice_name,
                    "emotion": emotion,
                    "text": enriched["text"],
                    "wav_path": enriched["wav_path"],
                    "src": enriched["src"],
                    "duration_s": enriched["duration_s"],
                    "cps": enriched["cps"],
                },
            )

    manifest_lines.sort(key=lambda item: int(item.get("beat_index", 0)))
    updated_native_data = _apply_voiceover(native_data, manifest_lines)
    status = "cached" if all(line["cache_status"] == "cached" for line in manifest_lines) else "generated"
    manifest = {
        "status": status,
        "product_id": product_id,
        "voice": voice_name,
        "emotion": emotion,
        "sample_rate": 48000,
        "lines": manifest_lines,
    }
    _write_json(run_dir / "vo_manifest.json", manifest)
    return {
        "status": status,
        "native_data": updated_native_data,
        "manifest": manifest,
        "human_gates": [],
    }
