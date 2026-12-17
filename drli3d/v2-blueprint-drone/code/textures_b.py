"""Textures for the 'blueprint workshop' style (versions 2 and 3)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
os.makedirs(OUT, exist_ok=True)
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
INTER = "/usr/share/fonts/opentype/inter/"

def blueprint_mat(name, drawing):
    W, H = 3000, 2200  # 60 x 44 cm, 50 px per cm
    img = Image.new("RGB", (W, H), (88, 140, 214))
    d = ImageDraw.Draw(img)
    for i in range(0, W, 25):
        d.line([(i, 0), (i, H)], fill=(150, 188, 236) if i % 250 else (205, 225, 250), width=1 if i % 250 else 3)
    for j in range(0, H, 25):
        d.line([(0, j), (W, j)], fill=(150, 188, 236) if j % 250 else (205, 225, 250), width=1 if j % 250 else 3)
    d.rectangle([0, 0, W - 1, H - 1], outline=(235, 242, 255), width=10)
    cx, cy = W // 2, H // 2
    white = (245, 248, 255)
    if drawing == "drone":
        R = 340; off = 400
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx + sx * off, cy + sy * off
                d.ellipse([x - R, y - R, x + R, y + R], outline=white, width=9)
                d.ellipse([x - 80, y - 80, x + 80, y + 80], outline=white, width=7)
                d.line([(cx + sx * 90, cy + sy * 90), (x - sx * 60, y - sy * 60)], fill=white, width=7)
        d.rounded_rectangle([cx - 125, cy - 290, cx + 125, cy + 290], 60, outline=white, width=9)
    else:  # balancing robot front/side outline
        d.rounded_rectangle([cx - 330, cy - 620, cx + 330, cy + 380], 40, outline=white, width=9)
        for sx in (-1, 1):
            x = cx + sx * 520
            d.ellipse([x - 240, cy + 260, x + 240, cy + 740], outline=white, width=9)
            d.ellipse([x - 60, cy + 440, x + 60, cy + 560], outline=white, width=7)
        d.line([(cx - 520, cy + 500), (cx + 520, cy + 500)], fill=white, width=7)
        d.arc([cx - 900, cy - 1100, cx + 900, cy + 700], 200, 340, fill=white, width=7)
    d.text((80, H - 120), "DRLI3D  ·  BLUEPRINT MAT  ·  1 SQ = 5 MM", fill=(225, 236, 252), font=ImageFont.truetype(MONO, 46))
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    img.save(f"{OUT}/{name}.png")

blueprint_mat("bp_drone", "drone")
blueprint_mat("bp_robot", "robot")

# carbon fibre twill
S = 512
img = Image.new("RGB", (S, S), (18, 18, 20))
d = ImageDraw.Draw(img)
c = 32
for i in range(0, S, c):
    for j in range(0, S, c):
        k = ((i // c) + (j // c)) % 2
        for t in range(c):
            v = int(25 + 55 * math.sin(math.pi * t / c))
            if k:
                d.line([(i + t, j), (i + t, j + c)], fill=(v, v, v + 3))
            else:
                d.line([(i, j + t), (i + c, j + t)], fill=(v - 6, v - 6, v - 3))
img.save(f"{OUT}/carbon.png")

# pegboard
W, H = 2000, 1000
img = Image.new("RGB", (W, H), (78, 76, 74))
d = ImageDraw.Draw(img)
for x in range(25, W, 50):
    for y in range(25, H, 50):
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(30, 29, 28))
img.save(f"{OUT}/pegboard.png")

# ESC board (blue, MOSFET grid, pads)
img = Image.new("RGB", (512, 512), (24, 60, 170))
d = ImageDraw.Draw(img)
for (ox, oy) in ((40, 40), (290, 40), (40, 290), (290, 290)):
    for i in range(3):
        for j in range(3):
            x, y = ox + i * 62, oy + j * 62
            d.rectangle([x, y, x + 50, y + 50], fill=(185, 192, 205))
for (x, y) in ((10, 230), (470, 230), (230, 10), (230, 470)):
    d.rectangle([x, y, x + 32, y + 52], fill=(215, 170, 80))
d.text((205, 238), "4in1", fill=(220, 230, 255), font=ImageFont.truetype(MONO, 32))
img.save(f"{OUT}/esc.png")

# flight controller
img = Image.new("RGB", (512, 512), (20, 20, 24))
d = ImageDraw.Draw(img)
d.rectangle([186, 186, 326, 326], fill=(40, 40, 45))
d.rectangle([230, 120, 290, 170], fill=(235, 235, 238))
for k in range(16):
    d.rectangle([30 + k * 28, 470, 44 + k * 28, 490], fill=(215, 170, 80))
d.text((150, 360), "F7  FC", fill=(220, 220, 225), font=ImageFont.truetype(MONO, 40))
d.polygon([(256, 40), (236, 80), (276, 80)], fill=(240, 240, 240))
img.save(f"{OUT}/fc.png")

# LiPo label
img = Image.new("RGB", (1024, 512), (150, 185, 225))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 1024, 60], fill=(60, 70, 90))
d.text((60, 130), "6S  1300mAh", fill=(25, 35, 60), font=ImageFont.truetype(INTER + "Inter-Black.otf", 110))
d.text((60, 290), "22.2V  120C  LiPo", fill=(40, 55, 85), font=ImageFont.truetype(INTER + "Inter-Bold.otf", 70))
img.save(f"{OUT}/lipo.png")

# capacitor sleeve
img = Image.new("RGB", (512, 256), (20, 20, 22))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 512, 40], fill=(150, 150, 155))
d.text((40, 90), "1000 µF  35V", fill=(200, 200, 205), font=ImageFont.truetype(MONO, 54))
img.save(f"{OUT}/cap.png")

# bench instrument screen (oscilloscope)
img = Image.new("RGB", (400, 260), (10, 25, 20))
d = ImageDraw.Draw(img)
pts = [(x, 130 + 60 * math.sin(x / 18.0)) for x in range(0, 400, 3)]
d.line(pts, fill=(80, 240, 140), width=4)
img.save(f"{OUT}/scope.png")

# DrLi3d logo plate for screens
img = Image.new("RGB", (1600, 1000), (240, 242, 246))
d = ImageDraw.Draw(img)
d.rounded_rectangle([500, 330, 640, 470], 30, fill=(24, 150, 160))
d.text((530, 335), "D", fill="white", font=ImageFont.truetype(INTER + "Inter-Black.otf", 110))
d.text((670, 330), "DRLI3D", fill=(30, 40, 50), font=ImageFont.truetype(MONO, 120))
img.save(f"{OUT}/laptop_light.png")
print("ok")
