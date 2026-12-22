from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "carson-cortana.ico"
OUT.parent.mkdir(parents=True, exist_ok=True)
S = 512
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((12, 12, 500, 500), radius=112, fill=(4, 13, 27, 255), outline=(25, 105, 195, 255), width=10)
# Soft cyan outer ring
glow = Image.new("RGBA", im.size, (0,0,0,0))
gd = ImageDraw.Draw(glow)
gd.arc((86, 86, 426, 426), 42, 318, fill=(0, 174, 255, 150), width=54)
glow = glow.filter(ImageFilter.GaussianBlur(18))
im = Image.alpha_composite(im, glow)
d = ImageDraw.Draw(im)
# Bold C-shaped arc, leaving the right side open
d.arc((104, 104, 408, 408), 48, 312, fill=(39, 197, 255, 255), width=54)
# Orbit swoosh
orbit = Image.new("RGBA", im.size, (0,0,0,0))
od = ImageDraw.Draw(orbit)
od.arc((38, 135, 472, 382), 190, 350, fill=(41, 181, 255, 255), width=13)
orbit = orbit.filter(ImageFilter.GaussianBlur(2))
im = Image.alpha_composite(im, orbit)
d = ImageDraw.Draw(im)
d.polygon([(385,82),(397,108),(423,120),(397,132),(385,158),(373,132),(347,120),(373,108)], fill=(120,239,255,255))
im.save(OUT, format="ICO", sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
print(f"Created {OUT}")
