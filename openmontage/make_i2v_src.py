# -*- coding: utf-8 -*-
# Tạo ảnh nguồn 9:16 cho RunningHub Wan2.2 i2v: sản phẩm thật trên nền brand + glow.
from PIL import Image, ImageDraw, ImageFilter
import os
PUB = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
OUT = r"D:\KOC-Video-Studio\openmontage\i2v_src"
os.makedirs(OUT, exist_ok=True)
W, H = 720, 1280

def grad_bg(top, bot):
    bg = Image.new("RGB", (W, H))
    px = bg.load()
    for y in range(H):
        t = y / H
        px_row = (int(top[0]*(1-t)+bot[0]*t), int(top[1]*(1-t)+bot[1]*t), int(top[2]*(1-t)+bot[2]*t))
        for x in range(W):
            px[x, y] = px_row
    return bg.convert("RGBA")

def glow(bg, cx, cy, rx, ry, col):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=col)
    g = g.filter(ImageFilter.GaussianBlur(70))
    return Image.alpha_composite(bg, g)

def place(bg, prod_path, hfrac=0.62, dy=30):
    p = Image.open(prod_path).convert("RGBA")
    th = int(H * hfrac); tw = int(p.width * th / p.height)
    p = p.resize((tw, th), Image.LANCZOS)
    # soft drop shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = p.split()[3].resize((tw, th))
    shimg = Image.new("RGBA", (tw, th), (40, 20, 70, 130)); shimg.putalpha(a)
    sh.alpha_composite(shimg, ((W-tw)//2, (H-th)//2+dy+22))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    bg = Image.alpha_composite(bg, sh)
    bg.alpha_composite(p, ((W-tw)//2, (H-th)//2+dy))
    return bg

# VELVET — nền lavender
v = grad_bg((244, 239, 251), (199, 177, 229))
v = glow(v, W//2, H//2-10, 250, 300, (255, 250, 255, 150))
v = place(v, os.path.join(PUB, "velvet_tube.png"), 0.60, 24)
v.convert("RGB").save(os.path.join(OUT, "velvet_src.png"), quality=95)
print("velvet_src.png OK")

# SNAIL — nền cream/champagne (nếu có cut_snail_full)
snail = os.path.join(PUB, "cut_snail_full.png")
if os.path.exists(snail):
    s = grad_bg((246, 239, 225), (212, 190, 146))
    s = glow(s, W//2, H//2-10, 250, 300, (255, 252, 240, 150))
    s = place(s, snail, 0.58, 24)
    s.convert("RGB").save(os.path.join(OUT, "snail_src.png"), quality=95)
    print("snail_src.png OK")
print("DONE")
