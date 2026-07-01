from rembg import remove
from PIL import Image

src = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public\image-1782188112188.png"
pub = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"

img = Image.open(src).convert("RGBA")
print("src", img.size)

# Pre-crop to a region centered on the bottle (drops most marketing badges)
region = img.crop((455, 130, 800, 850))  # left, top, right, bottom

# rembg isolates the 3D bottle, dropping flat badges + background
out = remove(region)

# auto-tighten to the non-transparent bottle
bbox = out.getbbox()
clean = out.crop(bbox) if bbox else out
clean.save(pub + r"\product_clean.png")            # transparent bottle
print("clean", clean.size, "bbox", bbox)

# white-bg version (for i2v that needs a filled frame)
bg = Image.new("RGBA", clean.size, (255, 255, 255, 255))
Image.alpha_composite(bg, clean).convert("RGB").save(pub + r"\product_white.png")

# also a full-image isolation as a fallback to compare
full = remove(img)
fb = full.getbbox()
(full.crop(fb) if fb else full).save(pub + r"\product_nobg_full.png")
print("full bbox", fb)
print("DONE")
