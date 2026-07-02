from pathlib import Path

from PIL import Image

# relative to this script — the studio folder stays portable (audit A-L7: no absolute D:\ paths)
_RC = Path(__file__).resolve().parent / "remotion-composer"
src = str(_RC / "out" / "SẢ CHANH - DẠNG XỊT 500ML.png")
dst = str(_RC / "public" / "cut_sachanh.png")
img = Image.open(src).convert("RGBA")
c = img.getpixel((5, 5))
print("corner px:", c, flush=True)
if c[3] < 10:
    out = img
    print("nen da trong -> chi crop sat chai", flush=True)
else:
    from rembg import remove
    out = remove(img)
    print("chay rembg tach nen", flush=True)
bbox = out.getbbox()
out = out.crop(bbox)
out.save(dst)
print("SAVED", out.size, flush=True)
