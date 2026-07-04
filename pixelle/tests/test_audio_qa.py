from pixelle_video.services.audio_qa import (
    check_audio_metadata,
    check_duration_match,
    parse_ffprobe_audio_streams,
    parse_silencedetect,
    parse_volumedetect,
)


def test_flags_wrong_audio_sample_rate_from_ffprobe_output():
    streams = parse_ffprobe_audio_streams(
        "[STREAM]\ncodec_type=audio\nsample_rate=44100\nchannels=2\n[/STREAM]\n"
    )

    issues = check_audio_metadata(streams)

    assert [issue.code for issue in issues] == ["AUDIO_SAMPLE_RATE"]


def test_flags_invalid_audio_sample_rate_as_metadata_issue():
    streams = parse_ffprobe_audio_streams(
        "[STREAM]\ncodec_type=audio\nsample_rate=N/A\nchannels=2\n[/STREAM]\n"
    )

    issues = check_audio_metadata(streams)

    assert [issue.code for issue in issues] == ["AUDIO_METADATA_INVALID"]


def test_flags_missing_audio_stream_from_ffprobe_output():
    streams = parse_ffprobe_audio_streams(
        "[STREAM]\ncodec_type=video\nwidth=1080\nheight=1920\n[/STREAM]\n"
    )

    issues = check_audio_metadata(streams)

    assert [issue.code for issue in issues] == ["AUDIO_STREAM_MISSING"]


def test_flags_silence_gap_over_floor():
    text = "silence_start: 44.50\nsilence_end: 45.40 | silence_duration: 0.90\n"

    issues = parse_silencedetect(text)

    assert [issue.code for issue in issues] == ["AUDIO_SILENCE_GAP"]
    assert issues[0].start_ms == 44500
    assert issues[0].end_ms == 45400


def test_flags_trailing_silence_when_media_duration_is_known():
    text = "silence_start: 57.20\n"

    issues = parse_silencedetect(text, media_duration_ms=58100)

    assert [issue.code for issue in issues] == ["AUDIO_SILENCE_GAP"]
    assert issues[0].start_ms == 57200
    assert issues[0].end_ms == 58100


def test_ignores_silence_gap_within_floor():
    text = "silence_start: 12.00\nsilence_end: 12.50 | silence_duration: 0.50\n"

    assert parse_silencedetect(text) == []


def test_flags_peak_above_limit():
    issues = parse_volumedetect("max_volume: -0.4 dB\n")

    assert [issue.code for issue in issues] == ["AUDIO_PEAK"]


def test_flags_audio_video_duration_mismatch_over_floor():
    issues = check_duration_match(video_duration_ms=58100, audio_duration_ms=57900)

    assert [issue.code for issue in issues] == ["AUDIO_DURATION_MISMATCH"]
