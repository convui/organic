"""Render the README cover using the real Convui Organic fonts."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
im = Image.new("RGB", (1500, 540), "#3C526D")
d = ImageDraw.Draw(im)

def font(style, size):
    return ImageFont.truetype(str(root / "fonts" / f"ConvuiOrganic-{style}.ttf"), size)

def write(x, y, text, style, size, color):
    d.text((x, y), text, font=font(style, size), fill=color, anchor="lt")

paper, butter, ink = "#F2F1EB", "#E6D699", "#202A36"
d.rectangle((1020, 0, 1500, 540), fill=butter)
write(66, 48, "convui / type", "Medium", 29, butter)
write(60, 125, "Convui", "Medium", 118, paper)
write(60, 244, "Organic", "Medium", 118, paper)
d.line((66, 393, 950, 393), fill="#8190A1", width=2)
write(66, 430, "An original type family for digital interfaces.", "Regular", 29, paper)
write(1082, 110, "Aa", "Regular", 245, ink)
write(1082, 369, "á ã ç 012", "Medium", 51, ink)
im.save(root / "proof" / "ConvuiOrganic-README-Cover.png", optimize=True)
