from PIL import Image, ImageOps
ref = r"D:\KOC-Video-Studio\openmontage\remotion-composer\out\Tẩy Lông Velvet.jpg"
pub = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
img = Image.open(ref).convert("L")  # grayscale
alpha = ImageOps.invert(img)        # trắng->0 (trong suốt), đen->255 (đặc)
alpha = alpha.point(lambda a: 0 if a < 78 else min(255, int(a * 1.35)))  # xóa vệt mờ, đậm nét chữ
rgba = Image.new("RGBA", img.size, (32, 22, 60, 0))  # mực tím đậm hợp tông
rgba.putalpha(alpha)
bb = rgba.getbbox()
if bb:
    rgba = rgba.crop(bb)
rgba.save(pub + r"\velvet_logo.png")
print("LOGO", rgba.size, flush=True)
print("DONE", flush=True)
