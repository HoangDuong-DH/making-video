import numpy as np
from PIL import Image
src = r"D:\KOC-Video-Studio\openmontage\remotion-composer\out\ảnh logo serum.jpg"
dst = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\cut_logo.png"
img = Image.open(src).convert("RGBA")
arr = np.array(img)
white = (arr[:, :, 0] > 236) & (arr[:, :, 1] > 236) & (arr[:, :, 2] > 236)
arr[white, 3] = 0
out = Image.fromarray(arr)
bbox = out.getbbox()
if bbox:
    out = out.crop(bbox)
out.save(dst)
print("SAVED", out.size, flush=True)
