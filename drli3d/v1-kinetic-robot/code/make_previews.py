import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import *
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/home/user/RingME/drli3d/previews"
os.makedirs(OUT, exist_ok=True)

def v1(path, title, sub, words, active, colors, extra=None):
    def fn(im):
        channel_pill(im)
        if title:
            h = tag(im, W / 2, 175, title, ORANGE, size=58, angle=-1.5)
            if sub: tag(im, W / 2, 175 + h - 18, sub, (245, 242, 232), fg=(30, 30, 30), size=34, angle=1.0, fnt=INTER + "Inter-Bold.otf")
        kinetic_caption(im, words, active, colors)
        if extra: extra(im)
    return fn

def big_yellow(text):
    def f(im): tag(im, W / 2, 330, text, YELLOW, fg=(20, 20, 20), size=110, angle=-2)
    return f

V1 = [
    ("v1/t_1.0.jpg", v1(None, "SMALLER THAN A MUG", None, ["it", "never", "falls"], 2, {2: GREEN})),
    ("v1/t_10.0.jpg", v1(None, "ESP32", "TALKS TO YOUR PHONE · BLUETOOTH", ["over", "bluetooth"], 1, {1: ORANGE})),
    ("v1/t_12.8.jpg", v1(None, "2 × N20 GEAR MOTORS", None, ["one", "on", "each", "side"], 3, {3: ORANGE})),
    ("v1/t_27.9.jpg", v1(None, "TIPS OVER ⚠", None, ["and", "crashes"], 1, {1: YELLOW})),
    ("v1/t_42.0.jpg", v1(None, "STAYS UPRIGHT ✓", None, ["catches", "itself"], 1, {1: GREEN})),
]
V2 = [
    ("test/b_1.jpg", "from scratch."),
    ("test/b_2.jpg", "the copper windings"),
    ("test/b_3.jpg", "Solder a 1000 µF"),
    ("test/b_4.jpg", "2 counter-clockwise"),
    ("test/b_5.jpg", "in series for 22.2 V."),
]
V3 = [
    ("v3/t_1.0.jpg", "on just two wheels."),
    ("v3/t_10.0.jpg", "talks to your phone"),
    ("v3/t_16.0.jpg", "a TB6612 motor driver"),
    ("v3/t_27.9.jpg", "or it tips over."),
    ("v3/t_32.0.jpg", "an MPU6050 gyro"),
]
def board(items, name, label):
    tiles = []
    for i, it in enumerate(items):
        if name == "v1":
            p, fn = it
        else:
            p, cap = it
            fn = (lambda c, idx: (lambda im: (mono_caption(im, c), mono_brand(im) if idx == 0 and False else None)))(cap, i)
        out = os.path.join(OUT, f"{name}_{i+1}.jpg")
        finish(os.path.join(HERE, p), out, fn)
        tiles.append(Image.open(out).resize((432, 768)))
    sheet = Image.new("RGB", (432 * 5 + 60, 768 + 110), (18, 18, 22))
    d = ImageDraw.Draw(sheet)
    d.text((20, 25), label, font=font(INTER + "Inter-Black.otf", 48), fill="white")
    for i, t in enumerate(tiles):
        sheet.paste(t, (10 + i * 442, 100))
    sheet.save(os.path.join(OUT, f"{name}_board.jpg"), quality=90)

board(V1, "v1", "VERSION 1 — kinetic captions, teal mat (style of video 1)")
board(V2, "v2", "VERSION 2 — FPV drone, blueprint workshop (style of video 2)")
board(V3, "v3", "VERSION 3 — balancing robot, blueprint workshop (style of video 2)")
print("ok")
