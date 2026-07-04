import pytest

from pixelle_video.services.visual_beats import (
    FrameSample,
    beats_from_samples,
    build_contact_sheet_command,
    build_frame_extract_commands,
    compute_sample_times,
)


def test_compute_sample_times_uses_segment_midpoints():
    assert compute_sample_times(duration_ms=10000, max_samples=4) == (
        1250,
        3750,
        6250,
        8750,
    )


def test_beats_from_samples_builds_contiguous_ranges_with_provenance():
    samples = (
        FrameSample(index=0, time_ms=1000, path="frames/vb_000.jpg"),
        FrameSample(index=1, time_ms=3000, path="frames/vb_001.jpg"),
    )

    beats = beats_from_samples(samples, duration_ms=4000)

    assert [(beat.start_ms, beat.end_ms) for beat in beats] == [(0, 2000), (2000, 4000)]
    assert beats[0].scene == "visual beat 1"
    assert beats[0].frame_path == "frames/vb_000.jpg"
    assert beats[0].confidence == 0.5
    assert beats[0].provenance == "generated"


def test_frame_extract_commands_are_deterministic_recipes():
    commands = build_frame_extract_commands(
        video_path="input.mp4",
        sample_times_ms=(1250, 3750),
        out_dir="frames",
    )

    assert commands[0] == (
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-ss",
        "1.250",
        "-i",
        "input.mp4",
        "-frames:v",
        "1",
        "-vf",
        "scale=820:-1:flags=lanczos",
        "-q:v",
        "2",
        "frames/vb_000.jpg",
    )
    assert commands[1][-1] == "frames/vb_001.jpg"


def test_contact_sheet_command_uses_xstack_layout():
    command = build_contact_sheet_command(
        frame_paths=("frames/vb_000.jpg", "frames/vb_001.jpg", "frames/vb_002.jpg"),
        out_path="contact.jpg",
        cols=2,
    )

    assert command[:7] == (
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-i",
        "frames/vb_000.jpg",
    )
    assert "-filter_complex" in command
    assert any("xstack=inputs=3:layout=0_0|360_0|0_640[o]" in arg for arg in command)
    assert command[-1] == "contact.jpg"


def test_contact_sheet_command_handles_single_frame_without_xstack():
    command = build_contact_sheet_command(
        frame_paths=("frames/vb_000.jpg",),
        out_path="contact.jpg",
    )

    assert command == (
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-i",
        "frames/vb_000.jpg",
        "-vf",
        "scale=360:640",
        "-frames:v",
        "1",
        "contact.jpg",
    )


def test_contact_sheet_command_rejects_invalid_grid_dimensions():
    with pytest.raises(ValueError):
        build_contact_sheet_command(
            frame_paths=("frames/vb_000.jpg", "frames/vb_001.jpg"),
            out_path="contact.jpg",
            cols=0,
        )
