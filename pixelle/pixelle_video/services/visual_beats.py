from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class FrameSample:
    index: int
    time_ms: int
    path: str
    provenance: str = "generated"


@dataclass(frozen=True)
class VisualBeatCandidate:
    id: str
    start_ms: int
    end_ms: int
    scene: str
    frame_time_ms: int
    frame_path: str
    onscreen_text: tuple[str, ...] = ()
    confidence: float = 0.5
    provenance: str = "generated"

    def to_dict(self) -> dict:
        return asdict(self)


def compute_sample_times(duration_ms: int, max_samples: int = 6) -> tuple[int, ...]:
    if duration_ms <= 0 or max_samples <= 0:
        return ()

    sample_count = min(max_samples, max(1, duration_ms // 1000))
    segment_ms = duration_ms / sample_count
    return tuple(int(round(segment_ms * (index + 0.5))) for index in range(sample_count))


def beats_from_samples(
    samples: Sequence[FrameSample],
    duration_ms: int,
    scene_prefix: str = "visual beat",
) -> tuple[VisualBeatCandidate, ...]:
    if duration_ms <= 0 or not samples:
        return ()

    ordered = tuple(sorted(samples, key=lambda sample: sample.time_ms))
    boundaries = [0]
    boundaries.extend(
        int(round((previous.time_ms + current.time_ms) / 2))
        for previous, current in zip(ordered, ordered[1:])
    )
    boundaries.append(duration_ms)

    return tuple(
        VisualBeatCandidate(
            id=f"beat_{index + 1}",
            start_ms=boundaries[index],
            end_ms=boundaries[index + 1],
            scene=f"{scene_prefix} {index + 1}",
            frame_time_ms=sample.time_ms,
            frame_path=sample.path,
            provenance=sample.provenance,
        )
        for index, sample in enumerate(ordered)
    )


def build_frame_extract_commands(
    video_path: str,
    sample_times_ms: Sequence[int],
    out_dir: str,
    width: int = 820,
    prefix: str = "vb",
) -> tuple[tuple[str, ...], ...]:
    output_dir = Path(out_dir).as_posix()
    commands: list[tuple[str, ...]] = []

    for index, sample_time_ms in enumerate(sample_times_ms):
        output_path = f"{output_dir}/{prefix}_{index:03d}.jpg"
        commands.append(
            (
                "ffmpeg",
                "-hide_banner",
                "-v",
                "error",
                "-y",
                "-ss",
                f"{sample_time_ms / 1000:.3f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-vf",
                f"scale={width}:-1:flags=lanczos",
                "-q:v",
                "2",
                output_path,
            )
        )

    return tuple(commands)


def build_contact_sheet_command(
    frame_paths: Sequence[str],
    out_path: str,
    cols: int = 3,
    tile_width: int = 360,
    tile_height: int = 640,
) -> tuple[str, ...]:
    paths = tuple(str(path) for path in frame_paths)
    if not paths:
        return ()
    if cols <= 0:
        raise ValueError("cols must be greater than zero.")
    if tile_width <= 0 or tile_height <= 0:
        raise ValueError("tile dimensions must be greater than zero.")

    if len(paths) == 1:
        return (
            "ffmpeg",
            "-hide_banner",
            "-v",
            "error",
            "-y",
            "-i",
            paths[0],
            "-vf",
            f"scale={tile_width}:{tile_height}",
            "-frames:v",
            "1",
            str(out_path),
        )

    input_args = tuple(arg for path in paths for arg in ("-i", path))
    scaled_labels = "".join(
        f"[{index}:v]scale={tile_width}:{tile_height}[v{index}];"
        for index in range(len(paths))
    )
    stack_inputs = "".join(f"[v{index}]" for index in range(len(paths)))
    layout = "|".join(
        f"{(index % cols) * tile_width}_{(index // cols) * tile_height}"
        for index in range(len(paths))
    )
    filter_complex = (
        f"{scaled_labels}{stack_inputs}"
        f"xstack=inputs={len(paths)}:layout={layout}[o]"
    )

    return (
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        *input_args,
        "-filter_complex",
        filter_complex,
        "-map",
        "[o]",
        "-frames:v",
        "1",
        str(out_path),
    )
