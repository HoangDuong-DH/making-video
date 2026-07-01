from rembg import remove
from PIL import Image
jobs = [
    (r"D:\KOC-Video-Studio\openmontage\remotion-composer\out\serum vitaminC.jpg",      r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\cut_serum_full.png"),
    (r"D:\KOC-Video-Studio\openmontage\remotion-composer\out\serum vitaminC (2).jpg",  r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\cut_serum.png"),
]
for src, dst in jobs:
    img = Image.open(src).convert("RGBA")
    out = remove(img)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    out.save(dst)
    print("SAVED", dst, out.size, flush=True)
print("DONE", flush=True)
