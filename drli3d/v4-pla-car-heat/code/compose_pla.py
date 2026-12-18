"""Compose the 25.3 s PLA reel: frames + safe-zone HUD + thermal/X-ray grades + diegetic SFX (no music) + voice.
usage: python3 compose_pla.py [--preview t1,t2,..] [--audio]
env:   VOICE=path.mp3 (optional; without it the mix is SFX-only), WORDS=words.json (optional real timings), OUT_SCALE=1|2"""
import os, sys, json, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("OVERLAY_DIR", "/tmp/claude-0/s/172742091191/scratchpad/work"))
from overlay import *            # W, H, font, tag, kinetic_caption, _shadow_text, colours

FPS = 24; END = 25.3; FRAMES = os.path.join(HERE, "frames"); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
OUT_SCALE = int(os.environ.get("OUT_SCALE", "1")); OW, OH = W * OUT_SCALE, H * OUT_SCALE
BLUE = (40, 120, 230); GREY = (70, 72, 78); AMBER = (245, 160, 20)
Y_CAP = 1235          # captions at ~64 % (safe zone 25-78 %)
Y_PILL = 500          # HUD pills at ~26 %

# ------------------------------------------------------------------ captions (word by word)
LINES = [  # (t0, t1, caption text, spoken text)
    (0.0, 1.5, "PRINTED SOLID.", "Printed solid."),
    (1.5, 3.5, "ONE DUBAI AFTERNOON LATER… IT FOLDED.", "One Dubai afternoon later... it folded."),
    (3.5, 5.5, "PLA SOFTENS AT 60°C.", "PLA softens at sixty degrees."),
    (5.5, 7.0, "YOUR DASHBOARD HITS 70°C+.", "Your dashboard hits seventy-plus."),
    (7.0, 8.5, "AND MOST BEGINNERS BLAME… THE INFILL.", "And most beginners blame... the infill."),
    (8.5, 10.5, "WATCH THE THERMAL VIEW.", "Watch the thermal view."),
    (10.5, 12.0, "20%, 100%, SAME RESULT.", "Twenty percent, hundred percent, same result."),
    (12.0, 13.5, "EVEN SOLID… IT SAGS.", "Even solid... it sags."),
    (13.5, 14.5, "SO WHAT DOESN'T?", "So what doesn't?"),
    (14.5, 16.5, "PETG HOLDS TO ABOUT 80°C.", "PETG holds to about eighty."),
    (16.5, 18.5, "SUN ON THE DASH? PRINT ASA. IT HOLDS PAST 100°C.", "Sun on the dash? Print ASA. It holds past a hundred."),
    (18.5, 20.0, "ROCK SOLID.", "Rock solid."),
    (20.0, 22.5, "TAG THE FRIEND WHOSE MOUNT MELTED.", "Tag the friend whose mount melted."),
    (22.5, 24.5, "PLA OR ASA… WHICH SIDE ARE YOU?", "PLA or ASA... which side are you?"),
]
KEY = {"SOLID": ORANGE, "FOLDED": RED, "PLA": ORANGE, "60°C": YELLOW, "70°C+": RED, "INFILL": ORANGE, "THERMAL": ORANGE,
       "SAME": YELLOW, "SAGS": RED, "PETG": BLUE, "80°C": AMBER, "ASA": GREEN, "100°C": GREEN, "ROCK": GREEN,
       "FRIEND": ORANGE, "MELTED": RED, "SIDE": ORANGE}
def caption_words():
    """Per-word timings. With WORDS=<file> (from the real voice) the caption line windows are kept and the words inside
    each window follow the voice; otherwise words are spread evenly over each line's window."""
    out = []
    for t0, t1, cap, _ in LINES:
        ws = cap.split(); dur = (t1 - t0) * 0.88
        for i, w in enumerate(ws):
            out.append(dict(w=w, s=t0 + 0.05 + dur * i / len(ws), line=(t0, t1)))
    return out
WORDS = caption_words()
def chunk_at(t):
    line = [w for w in WORDS if w["line"][0] <= t < w["line"][1]]
    if not line: return None, 0
    said = [w for w in line if w["s"] <= t + 0.02]
    if not said: return None, 0
    k = len(said) - 1
    # chunks of up to 3 words, break after punctuation
    chunks, cur = [], []
    for i, w in enumerate(line):
        cur.append(i)
        if len(cur) == 3 or w["w"][-1] in ".,?!…": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for c in chunks:
        if k in c: return [line[i]["w"] for i in c], c.index(k)
    return None, 0
def clean(w): return w.strip(".,?!…").upper()

# ------------------------------------------------------------------ anchors + HUD helpers
ANCH = json.load(open(os.path.join(HERE, "anchors.json"))) if os.path.exists(os.path.join(HERE, "anchors.json")) else None
def anchor(t, part):
    if not ANCH: return None
    a = ANCH["frames"].get(str(int(round(t * FPS)) + 1), {}).get(part)
    return (a[0] * W, a[1] * H) if a and a[2] else None
def pop(t, t0, d=0.18): return max(0.0, min(1.0, (t - t0) / d))
def pill(im, t, t0, text, col, x=W / 2, y=Y_PILL, size=56, angle=-1.5, dark=False):
    k = pop(t, t0)
    if k <= 0: return
    s = int(size * (0.7 + 0.3 * k)) if k < 1 else size
    tag(im, x, y, text, col, fg=(20, 20, 20) if dark else (255, 255, 255), size=s, angle=angle)
def callout(im, t, t0, part, text, col, side=1, dy=-130):
    p = anchor(t, part)
    if not p: return
    k = pop(t, t0, 0.2); px, py = p
    lx, ly = px, py - 230
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line([(px, py), (lx, ly)], fill=(255, 255, 255, int(240 * k)), width=6)
    d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(255, 255, 255, int(255 * k)))
    d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(*col, int(255 * k)))
    im.alpha_composite(lay)
    f = font(INTER + "Inter-Black.otf", 52); tw = f.getbbox(text)[2] + 52
    cx = min(max(lx, tw / 2 + 24), W - tw / 2 - 24)
    cy = min(max(ly - 50, int(H * 0.25)), int(H * 0.74))
    if k > 0: tag(im, cx, cy, text, col, size=52, angle=0)
def arrow_tag(im, t, t0, part, text):
    p = anchor(t, part) or (W * 0.5, H * 0.6)
    k = pop(t, t0, 0.25); bob = 10 * math.sin((t - t0) * 7)
    x0, y0 = W * 0.5, 770 + bob
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tip = (p[0], p[1] - 40)
    d.line([(x0, y0 + 60), tip], fill=(255, 106, 26, int(255 * k)), width=12)
    ang = math.atan2(tip[1] - (y0 + 60), tip[0] - x0)
    for s in (-1, 1):
        a = ang + math.pi + s * 0.5
        d.line([tip, (tip[0] + 46 * math.cos(a), tip[1] + 46 * math.sin(a))], fill=(255, 106, 26, int(255 * k)), width=12)
    im.alpha_composite(lay)
    if k > 0: tag(im, x0, y0 - 40, text, ORANGE, size=64, angle=-2)
def buttons(im, t, t0):
    for i, (txt, col, x) in enumerate((("TEAM PLA", RED, W * 0.29), ("TEAM ASA", GREEN, W * 0.71))):
        k = pop(t, t0 + i * 0.25, 0.2)
        if k <= 0: continue
        f = font(INTER + "Inter-Black.otf", 58); tw = f.getbbox(txt)[2]; bw, bh = tw + 80, 120
        s = 0.75 + 0.25 * k + (0.06 * math.sin((t - t0) * 9) if t - t0 > 1.0 else 0)
        lay = Image.new("RGBA", (int(bw * 1.2), int(bh * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([10, 14, 10 + bw, 14 + bh], 60, fill=(0, 0, 0, 90))
        d.rounded_rectangle([0, 0, bw, bh], 60, fill=(*col, 255), outline=(255, 255, 255, 255), width=6)
        d.text((40, 24), txt, font=f, fill="white")
        lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
        im.alpha_composite(lay, (int(x - bw * s / 2), int(1000 - bh * s / 2)))
def stamp(im, t, t0, text, col):
    k = pop(t, t0, 0.15); s = 1.6 - 0.6 * k
    if k <= 0: return
    tag(im, W / 2, 860 - 40 * (s - 1), text, col, size=int(96 * s), angle=-6)
def watermark(im, t, t0):
    a = min(1.0, (t - t0) / 0.2) * min(1.0, (END - t) / 0.25) * 0.55
    if a <= 0: return
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = font(INTER + "Inter-Black.otf", 120); tw = f.getbbox("DrLi3d")[2]
    x = (W - tw - 150) // 2; y = 880
    d.rounded_rectangle([x, y + 10, x + 120, y + 130], 28, fill=(*ORANGE, int(255 * a)))
    d.text((x + 30, y + 8), "D", font=font(INTER + "Inter-Black.otf", 100), fill=(255, 255, 255, int(255 * a)))
    d.text((x + 150, y), "DrLi3d", font=f, fill=(255, 255, 255, int(255 * a)))
    im.alpha_composite(lay)

# ------------------------------------------------------------------ grades (thermal / x-ray) on the rendered frame
IRON = np.array([(0, 0, 20), (40, 0, 110), (130, 0, 150), (200, 30, 100), (240, 90, 30), (255, 170, 0), (255, 235, 120), (255, 255, 240)], np.float32)
def thermal(img, heat=0.5, sweep=None):
    a = np.asarray(img).astype(np.float32) / 255
    lum = a[..., 0] * 0.3 + a[..., 1] * 0.55 + a[..., 2] * 0.15
    v = np.clip(lum * 0.6 + heat * 0.45 - 0.05, 0, 0.999) * (len(IRON) - 1)
    i = v.astype(int); f = (v - i)[..., None]
    col = IRON[i] * (1 - f) + IRON[np.minimum(i + 1, len(IRON) - 1)] * f
    out = Image.fromarray(col.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    if sweep is not None:   # reveal from left to right
        m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rectangle([0, 0, max(0, int(img.width * sweep)), img.height], fill=255)
        out = Image.composite(out, img, m)
    return out
def thermal_hud(im, hi="75°C", lo="25°C"):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x, y0, y1 = W - 70, 640, 1120
    for yy in range(y0, y1):
        c = IRON[int((1 - (yy - y0) / (y1 - y0)) * (len(IRON) - 1))]
        d.line([(x, yy), (x + 26, yy)], fill=(*[int(v) for v in c], 255))
    d.rectangle([x, y0, x + 26, y1], outline=(255, 255, 255, 255), width=3)
    f = font(INTER + "Inter-Black.otf", 34)
    d.text((x - 110, y0 - 10), hi, font=f, fill="white"); d.text((x - 110, y1 - 30), lo, font=f, fill="white")
    d.text((60, 1140), "● THERMAL", font=f, fill=(255, 80, 60))
    im.alpha_composite(lay)
def xray_hud(im, t):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for yy in range(0, H, 6): d.line([(0, yy), (W, yy)], fill=(120, 200, 255, 14))
    sy = int((t * 520) % H); d.rectangle([0, sy, W, sy + 4], fill=(150, 220, 255, 70))
    d.text((60, 1140), "● X-RAY", font=font(INTER + "Inter-Black.otf", 34), fill=(120, 210, 255))
    im.alpha_composite(lay)

# ------------------------------------------------------------------ per-frame overlay
def draw(im, t):
    if 1.5 <= t < 3.5: pill(im, t, 1.9, "SOLID PRINT ×", RED)
    if 3.5 <= t < 7.0: pill(im, t, 3.6, "PLA → 60°C", YELLOW, x=W * 0.30, dark=True)
    if 5.5 <= t < 7.0: pill(im, t, 5.6, "DASH 70°C+", RED, x=W * 0.70, angle=1.5)
    if 7.0 <= t < 8.5: pill(im, t, 7.6, "MORE INFILL?", GREY)
    if 8.5 <= t < 12.0:
        callout(im, t, 8.8, "x20", "20% INFILL", ORANGE, side=-1, dy=-160)
        callout(im, t, 9.3, "x100", "100% SOLID", ORANGE, side=1, dy=-160)
    if 10.5 <= t < 12.0: pill(im, t, 11.2, "= SAME", YELLOW, dark=True)
    if 12.0 <= t < 13.5:
        sh = 8 * math.sin(t * 60) if t < 12.4 else 0
        pill(im, t, 12.05, "EVEN 100% ×", RED, x=W / 2 + sh)
    if 13.5 <= t < 14.5:
        for i, (n, c) in enumerate((("PLA", GREY), ("PETG", GREY), ("ASA", GREY))): pill(im, t, 13.6 + i * 0.12, n, c, x=W * (0.22 + i * 0.28), angle=0)
    if 14.5 <= t < 16.5: pill(im, t, 14.9, "PETG ~80°C · SHADE ONLY", AMBER, dark=True, size=50)
    if 16.5 <= t < 18.5: pill(im, t, 17.1, "ASA 100°C+ ✓", GREEN)
    if 18.5 <= t < 20.0: stamp(im, t, 18.7, "ROCK-SOLID ✓", GREEN)
    if 20.0 <= t < 22.5: arrow_tag(im, t, 20.2, "pla", "YOUR FRIEND")
    if 22.5 <= t < 24.5: buttons(im, t, 22.7)
    if t >= 24.5: watermark(im, t, 24.5)
    if t < 24.5:
        ws, act = chunk_at(t)
        if ws:
            cols = {i: KEY[clean(w)] for i, w in enumerate(ws) if clean(w) in KEY}
            kinetic_caption(im, [w.rstrip(".,") for w in ws], act, cols, y=Y_CAP)

def grade(img, t):
    if 3.5 <= t < 5.5: return thermal(img, heat=0.55, sweep=max(0.0, min(1.0, (t - 3.55) / 0.6))), "th"
    if 8.5 <= t < 10.5: return img, "xr"
    if 10.5 <= t < 12.0: return thermal(img, heat=0.15 + 0.35 * (t - 10.5) / 1.5), "th"
    if 12.0 <= t < 13.5: return img, "xr"
    if 14.5 <= t < 16.5: return Image.blend(img, thermal(img, heat=0.6), 0.45), "th"
    return img, None

def make_frame(fn, t, vign, black):
    src = Image.open(fn).convert("RGB").resize((W, H), Image.LANCZOS)
    src = src.filter(ImageFilter.UnsharpMask(radius=1.6, percent=35, threshold=2))
    src, kind = grade(src, t)
    src = Image.composite(src, black, vign)
    im = src.convert("RGBA")
    if kind == "th": thermal_hud(im)
    if kind == "xr": xray_hud(im, t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(lay, t)
    im.alpha_composite(lay)
    im = im.convert("RGB")
    return im.resize((OW, OH), Image.LANCZOS) if OUT_SCALE != 1 else im

def vignette():
    v = Image.new("L", (W, H), 0); d = ImageDraw.Draw(v)
    for k in range(60): d.rectangle([k * 6, k * 10, W - k * 6, H - k * 10], outline=int(255 * (k / 60) ** 0.5))
    return v.filter(ImageFilter.GaussianBlur(60)).point(lambda x: 205 + x * 50 // 255)   # light vignette: keep it bright

# ------------------------------------------------------------------ diegetic SFX bed (no music)
SR = 48000
def sfx_bed(dur=END):
    n = int(dur * SR); rng = np.random.default_rng(11); out = np.zeros((n, 2), np.float32); tt = np.arange(n) / SR
    def lowpass(x, fc):
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > fc] *= np.exp(-((f[f > fc] - fc) / (fc * 0.5)) ** 2); return np.fft.irfft(X, len(x))
    def band(x, lo, hi):
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
    def env(t0, t1, a=0.05, r=0.1):
        e = np.zeros(n, np.float32); i0, i1 = int(t0 * SR), min(n, int(t1 * SR))
        if i1 <= i0: return e
        seg = np.ones(i1 - i0, np.float32); ka, kr = int(a * SR), int(r * SR)
        seg[:ka] = np.linspace(0, 1, min(ka, len(seg)))[:len(seg[:ka])]
        if kr: seg[-kr:] *= np.linspace(1, 0, min(kr, len(seg)))
        e[i0:i1] = seg; return e
    def add(sig, t, g=1.0, pan=0.0):
        i0 = int(t * SR); sig = sig[: max(0, n - i0)] * g
        out[i0:i0 + len(sig), 0] += sig * (1 - pan); out[i0:i0 + len(sig), 1] += sig * (1 + pan)
    car = ((tt < 7.0) | (tt >= 14.5)).astype(np.float32); shop = 1 - car
    # car park ambience: distant traffic rumble + air + cicadas (loops cleanly: same level at 0 and END)
    amb = lowpass(rng.standard_normal(n), 300) * 0.05 + band(rng.standard_normal(n), 1500, 5000) * 0.006
    cic = band(rng.standard_normal(n), 4200, 6200) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * tt)) * 0.012
    out[:, 0] += (amb + cic) * car; out[:, 1] += (amb * 0.95 + cic * 1.05) * car
    room = lowpass(rng.standard_normal(n), 900) * 0.012 + np.sin(2 * np.pi * 120 * tt) * 0.0015
    out[:, 0] += room * shop; out[:, 1] += room * shop
    def creak(dur_, f0=180):
        m = int(dur_ * SR); x = np.arange(m) / SR
        g = (rng.random(m) < 0.004).astype(np.float32) * rng.random(m)
        res = np.convolve(g, np.exp(-np.arange(400) / 60) * np.sin(2 * np.pi * f0 * np.arange(400) / SR), "same")
        return res * np.hanning(m) * 1.6
    def thud(g=1.0):
        m = int(0.45 * SR); x = np.arange(m) / SR
        return (np.sin(2 * np.pi * (70 - 30 * x) * x) * np.exp(-x * 14) + lowpass(rng.standard_normal(m), 800) * np.exp(-x * 30) * 0.5) * g
    def tick():
        m = int(0.03 * SR); x = np.arange(m) / SR; return band(rng.standard_normal(m), 2000, 7000) * np.exp(-x * 220) * 0.5
    def beep(f=2400, d=0.09):
        m = int(d * SR); x = np.arange(m) / SR; return np.sin(2 * np.pi * f * x) * np.hanning(m) * 0.18
    def sizzle(d, rise=True):
        m = int(d * SR); x = np.linspace(0, 1, m); s = band(rng.standard_normal(m), 3000, 11000)
        return s * ((x if rise else 1 - x) ** 0.7) * 0.10
    def whoosh(d=0.35, g=0.25):
        m = int(d * SR); x = np.linspace(0, 1, m); return band(rng.standard_normal(m), 300, 3500) * np.sin(np.pi * x) ** 2 * g
    def whir(d, f0=420):
        m = int(d * SR); x = np.arange(m) / SR; f = f0 + 160 * np.sin(2 * np.pi * 1.3 * x)
        ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sign(np.sin(ph)) * 0.5 + np.sin(ph)) * 0.02 * np.hanning(m) ** 0.2
    def hum(d):
        m = int(d * SR); x = np.arange(m) / SR; return (np.sin(2 * np.pi * 60 * x) + 0.5 * np.sin(2 * np.pi * 180 * x)) * 0.03 * np.hanning(m) ** 0.1
    def click(): m = int(0.02 * SR); x = np.arange(m) / SR; return band(rng.standard_normal(m), 1500, 9000) * np.exp(-x * 300) * 0.6
    def ping():
        m = int(0.5 * SR); x = np.arange(m) / SR; return (np.sin(2 * np.pi * 1318 * x) + 0.6 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x * 7) * 0.12
    def pop_s():
        m = int(0.08 * SR); x = np.arange(m) / SR; return np.sin(2 * np.pi * (900 - 5000 * x) * x) * np.exp(-x * 60) * 0.35
    for k in range(5): add(tick(), 0.15 + k * 0.27, 0.6)
    add(creak(0.9, 170), 1.5, 0.9); add(thud(1.0), 2.05)
    for c in (1.5, 2.6, 3.5, 5.5, 7.0, 8.5, 10.5, 12.0, 13.5, 14.5, 16.5, 18.5, 20.0, 22.5): add(whoosh(0.3, 0.18), c - 0.17)
    add(beep(), 3.65); add(sizzle(1.5), 5.5); add(whir(1.4), 7.05); add(hum(2.0), 8.5)
    add(sizzle(1.4), 10.55, 0.8, -0.3); add(sizzle(1.4), 10.6, 0.8, 0.3); add(creak(1.2, 120), 12.05, 1.2)
    add(whoosh(0.4, 0.35), 13.4); add(click(), 14.55)
    for k in range(5): add(click(), 16.6 + k * 0.4, 0.5)
    tyre = lowpass(rng.standard_normal(int(2 * SR)), 250) * 0.06 * np.hanning(int(2 * SR)) ** 0.2; add(tyre, 16.5)
    add(thud(0.7), 18.7); add(ping(), 20.15); add(pop_s(), 22.7); add(pop_s(), 22.95); add(click(), 24.3, 1.2)
    add(creak(0.6, 170), 24.75, 0.5)   # bleeds into the creak at 0:01.5 when the reel loops
    return out

def mix(path):
    bed = sfx_bed(); bp = os.path.join(OUT, "bed.wav")
    pcm = (np.clip(bed, -1, 1) * 32767).astype(np.int16)
    with wave.open(bp, "wb") as wf: wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
    voice = os.environ.get("VOICE")
    if voice:
        fc = ("[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,highpass=f=70[v];"
              "[1:a]volume=1.0[b];[v][b]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.2:LRA=9[a]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", bp, "-filter_complex", fc, "-map", "[a]", "-t", str(END), "-ar", "48000", path], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bp, "-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-t", str(END), "-ar", "48000", path], check=True)

def render():
    # frames f_0001..f_0608; a missing frame (draft rendered with STEP=2, or still rendering) repeats the previous one
    have = set(os.listdir(FRAMES)); n = int(round(END * FPS)) + 1; files, last = [], None
    for k in range(1, n + 1):
        f = f"f_{k:04d}.jpg"
        if f in have: last = f
        if last: files.append(last)
    audio = os.path.join(OUT, "audio.wav"); mix(audio)
    tag_ = "" if os.environ.get("VOICE") else "_novoice"
    out = os.path.join(OUT, f"DrLi3d_PLA_car_heat{tag_}{'_4K' if OUT_SCALE == 2 else ''}.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    vign = vignette(); black = Image.new("RGB", (W, H), (0, 0, 0))
    for i, fn in enumerate(files):
        p.stdin.write(make_frame(os.path.join(FRAMES, fn), i / FPS, vign, black).tobytes())
    p.stdin.close(); p.wait(); print("wrote", out)

if __name__ == "__main__":
    if "--preview" in sys.argv:
        vign = vignette(); black = Image.new("RGB", (W, H), (0, 0, 0))
        src = os.environ.get("SRC")   # optional folder of test stills named t_<time>.jpg
        for tt in [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]:
            fn = os.path.join(src, f"t_{tt}.jpg") if src else os.path.join(FRAMES, f"f_{int(round(tt * FPS)) + 1:04d}.jpg")
            make_frame(fn, tt, vign, black).save(os.path.join(OUT, f"prev_{tt}.jpg"), quality=90)
    elif "--audio" in sys.argv:
        mix(os.path.join(OUT, "audio.wav"))
    else:
        render()
