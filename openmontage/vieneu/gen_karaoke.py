# -*- coding: utf-8 -*-
# Tính timing karaoke (chunk 1-2 âm tiết) cho các dòng VO footage, dùng silencedetect để tôn trọng ngắt nghỉ.
import subprocess, re, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
PUB = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
FPS = 30.0

# (text, NARR.at absolute start frame).  Chỉ các cảnh footage.
LINES = {
    "vv1": ("Lông tay, lông chân rậm rạp khiến bạn ngại diện váy ngắn, áo hai dây, hay đi biển?", 8),
    "vv5": ("Chỉ bốn bước: thoa kem, đợi mười đến mười lăm phút, gạt nhẹ bằng thìa, rồi rửa sạch.", 631),
    "vv6": ("Dùng được cho vùng nách, tay, chân, và cả vùng bikini nhạy cảm.", 791),
    "vv7": ("Da mịn màng, êm ái, không đau rát, để bạn tự tin tỏa sáng mỗi ngày.", 907),
}

def dur(path):
    out = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)

def speech_segments(path, D):
    r = subprocess.run(["ffmpeg","-hide_banner","-i",path,"-af","silencedetect=noise=-33dB:d=0.09","-f","null","-"],
                       capture_output=True, text=True)
    log = r.stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends   = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    sil = []
    si = 0
    for s in starts:
        e = ends[si] if si < len(ends) else D
        sil.append((s, e)); si += 1
    speech, cur = [], 0.0
    for (s,e) in sil:
        if s > cur + 0.02: speech.append((cur, s))
        cur = max(cur, e)
    if cur < D - 0.02: speech.append((cur, D))
    speech = [(a,b) for (a,b) in speech if b-a > 0.05]
    return speech

def phrases(text):
    parts = re.split(r"[,:.!?]+", text)
    return [p.strip() for p in parts if p.strip()]

def sylls(phrase):
    return [w for w in re.split(r"\s+", phrase.strip()) if w]

def chunk(sl, size=2):
    return [" ".join(sl[i:i+size]) for i in range(0, len(sl), size)]

def build(text, at, path):
    D = dur(path)
    seg = speech_segments(path, D)
    phs = phrases(text)
    out = []
    if len(seg) == len(phs) and len(seg) > 0:
        mode = "phrase=segment"
        for (t0,t1), ph in zip(seg, phs):
            chs = chunk(sylls(ph), 2)
            wsum = sum(len(c.split()) for c in chs) or 1
            tcur = t0
            for c in chs:
                w = len(c.split())
                span = (t1 - t0) * (w / wsum)
                out.append((c, tcur, tcur + span))
                tcur += span
    else:
        mode = "global-even (seg=%d phr=%d)" % (len(seg), len(phs))
        allch = []
        for ph in phs:
            allch += chunk(sylls(ph), 2)
        if seg:
            ss, se = seg[0][0], seg[-1][1]
        else:
            ss, se = 0.0, D
        wsum = sum(len(c.split()) for c in allch) or 1
        tcur = ss
        for c in allch:
            w = len(c.split())
            span = (se - ss) * (w / wsum)
            out.append((c, tcur, tcur + span))
            tcur += span
    rows = []
    for (c, s, e) in out:
        sf = round(at + s * FPS)
        ef = round(at + e * FPS)
        rows.append((c.upper(), sf, ef))
    return D, mode, rows

allrows = []
report = []
for key,(text,at) in LINES.items():
    path = os.path.join(PUB, "vo_%s_p.mp3" % key)
    D, mode, rows = build(text, at, path)
    report.append("%s  dur=%.2fs  %s  chunks=%d" % (key, D, mode, len(rows)))
    for (t,s,e) in rows:
        allrows.append((t,s,e))

# xuất TS
ts = "// AUTO-GENERATED bởi gen_karaoke.py — timing karaoke (frame tuyệt đối @30fps)\n"
ts += "export const KARAOKE_VV: { t: string; s: number; e: number }[] = [\n"
for (t,s,e) in allrows:
    tt = t.replace("\\","\\\\").replace('"','\\"')
    ts += '  { t: "%s", s: %d, e: %d },\n' % (tt, s, e)
ts += "];\n"
with open(r"D:\KOC-Video-Studio\openmontage\remotion-composer\src\karaokeVV.ts","w",encoding="utf-8") as f:
    f.write(ts)

print("\n".join(report))
print("TOTAL chunks:", len(allrows))
print("WROTE src/karaokeVV.ts")
