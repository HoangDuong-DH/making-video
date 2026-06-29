# -*- coding: utf-8 -*-
"""
selfeval_frames.py — REUSABLE self-eval frame extractor (video-use 'timeline_view' idea).
Given a rendered video + its cut frames, extracts the frames that matter for QA:
  - TRANSITION SEAMS: cut-3 (outgoing) and cut+8 (incoming landing) at every cut
  - BEAT MIDPOINTS: the settled middle of every beat (between cuts)
  - EDGES: first + last
Writes f_###.png + manifest.json {file: {frame, type}} so a review agent knows what each is.

Usage: python selfeval_frames.py <video.mp4> <out_dir> <cuts_csv> [fps]
"""
import sys, os, json, subprocess
from pathlib import Path

video = sys.argv[1]
out = sys.argv[2]
cuts = [int(x) for x in sys.argv[3].split(",") if x.strip()] if len(sys.argv) > 3 and sys.argv[3] else []
fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
Path(out).mkdir(parents=True, exist_ok=True)

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                           capture_output=True, text=True).stdout.strip())
total = int(dur * fps)

frames = {}  # frame -> type
for c in cuts:
    frames[max(0, c - 3)] = "seam-out"     # last frame of outgoing scene / mid-transition
    frames[min(total - 1, c + 8)] = "seam-in"  # incoming scene just landed
bounds = [0] + cuts + [total]
for i in range(len(bounds) - 1):
    mid = (bounds[i] + bounds[i + 1]) // 2
    frames.setdefault(mid, "beat")
frames.setdefault(6, "edge-first")
frames.setdefault(total - 6, "edge-last")

ordered = sorted(frames)
sel = "+".join(f"eq(n\\,{f})" for f in ordered)
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", video,
                "-vf", f"select='{sel}'", "-vsync", "0", os.path.join(out, "f_%03d.png")], check=True)

manifest = {f"f_{i+1:03d}.png": {"frame": fr, "type": frames[fr]} for i, fr in enumerate(ordered)}
json.dump(manifest, open(os.path.join(out, "manifest.json"), "w"), ensure_ascii=False, indent=1)
print(f"EXTRACTED {len(ordered)} frames -> {out}")
for k, v in manifest.items():
    print(f"  {k}: frame {v['frame']} ({v['type']})")
