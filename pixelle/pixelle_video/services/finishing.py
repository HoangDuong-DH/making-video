"""
finishing — post-render ffmpeg pass (Track-3). One subprocess per op (moviepy-tools SHAPE, no moviepy import).
Only for what the declarative renderer can't express. First op: uniform speed-up (video setpts + audio atempo,
pitch-preserved). Later: duck_bgm_under_vo (sidechaincompress), loudnorm, burned captions.
"""
from __future__ import annotations

import subprocess
from pathlib import Path


def speed_up(src: str, dst: str, factor: float = 1.2) -> dict:
    """Speed the WHOLE video (and audio, pitch-preserved) by `factor` (1.2 = +20% faster).
    atempo accepts 0.5–2.0 in one stage; for >2.0 we chain. Returns {ok, dst, factor}."""
    f = float(factor)
    # chain atempo stages so each stays within [0.5, 2.0]
    stages, rem = [], f
    while rem > 2.0:
        stages.append(2.0); rem /= 2.0
    while rem < 0.5:
        stages.append(0.5); rem /= 0.5
    stages.append(rem)
    atempo = ",".join(f"atempo={s:.6f}" for s in stages)
    fc = f"[0:v]setpts=PTS/{f}[v];[0:a]{atempo}[a]"
    r = subprocess.run(
        ["ffmpeg", "-y", "-i", src, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k", dst],
        capture_output=True, text=True,
    )
    ok = r.returncode == 0 and Path(dst).exists()
    return {"ok": ok, "dst": dst, "factor": f, "stderr_tail": "" if ok else r.stderr[-400:]}


if __name__ == "__main__":
    import sys
    s, d = sys.argv[1], sys.argv[2]
    fac = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
    print(speed_up(s, d, fac))
