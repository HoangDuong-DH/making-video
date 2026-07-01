from rembg import remove, new_session
from PIL import Image
ref = r"D:\KOC-Video-Studio\openmontage\remotion-composer\out\velvet_ref"
pub = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
session = new_session("isnet-general-use")
img = Image.open(ref + r"\vlevet.png").convert("RGBA")
tube = remove(img, session=session)
bb = tube.getbbox()
if bb:
    tube = tube.crop(bb)
tube.save(pub + r"\velvet_tube.png")
print("TUBE", tube.size, flush=True)
print("DONE", flush=True)
