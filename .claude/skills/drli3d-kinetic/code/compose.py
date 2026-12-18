"""Compose final DrLi3d short: rendered frames + captions/labels + mixed audio -> 1080x1920 mp4.
usage: python3 compose.py v1|v2|v3"""
import os, sys, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import *

HERE = os.path.dirname(os.path.abspath(__file__))
V = sys.argv[1]
SPEC = None
if V.endswith(".json"):  # new videos: one spec file per video (see SKILL.md)
    SPEC = json.load(open(V)); SPEC_DIR = os.path.dirname(os.path.abspath(V)); V = SPEC["name"]
    _p = lambda k: os.path.join(SPEC_DIR, SPEC[k])
    CFG = dict(frames=_p("frames"), fps=SPEC.get("fps", 30), voice=_p("voice"), words=_p("words"), style="kinetic",
               end=SPEC["end"], timing=None)
else:
  CFG = {
    "v1": dict(frames="frames/v1", fps=30, voice="vo.mp3", words="words.json", style="kinetic", end=47.0, timing=None),
    "v2": dict(frames="frames/v2", fps=24, voice="vo_v2.mp3", words="words_v2.json", style="mono", end=80.6, timing=None),
    "v3": dict(frames="frames/v3", fps=24, voice="vo_v3.mp3", words="words_v3.json", style="mono", end=46.3, timing="timing_v3.json"),
  }[V]
OUTDIR = os.environ.get("OUT", os.path.join(HERE, "out")); os.makedirs(OUTDIR, exist_ok=True)
FPS = CFG["fps"]
WORDS = json.load(open(os.path.join(HERE, CFG["words"])))

# ------------------------------------------------------------------ timelines (cuts + events for sound)
V1T = dict(build=4.08, esp=6.16, brain=8.28, ble=9.92, motors=11.84, side=12.4, driver=15.36, speed=18.32, power=19.04, volt=20.24,
           wire=22.28, p=23.28, g=23.88, s=24.48, letgo=25.44, tips=26.8, crash=27.76, rewind=28.92, mpu=30.88, tilt=34.72,
           lean=36.84, drive=37.92, catch=39.0, watch=40.03, letgo2=40.88, wobble=41.44, stands=43.6, end=44.3)
def robot_cuts(T):
    return [T["build"] - 0.08, T["esp"] - 0.86, T["motors"] - 0.99, T["driver"] - 1.51, T["power"] - 0.04, T["wire"] - 0.03,
            T["letgo"] - 0.39, T["rewind"] + 1.03, T["tilt"] - 1.07, T["lean"] + 0.01, T["watch"] - 0.03, T["end"]]
def robot_events(T):
    ev = [("whoosh_up", T["build"] + 0.15), ("pop", T["esp"] + 0.2), ("pop", T["side"] + 0.35), ("pop", T["side"] + 0.4),
          ("pop", T["driver"] + 0.1), ("whir", T["speed"] - 0.2, T["power"] + 0.2), ("slide", T["power"] + 0.2), ("click", T["power"] + 0.75),
          ("zip", T["p"] - 0.15), ("zip", T["g"] - 0.15), ("zip", T["s"] - 0.15), ("crash", T["crash"] - 0.05), ("rewind", T["rewind"], T["rewind"] + 0.9),
          ("pop", T["mpu"]), ("whir", T["drive"], T["catch"] + 0.4), ("whir", T["letgo2"], T["letgo2"] + 2.8), ("ding", T["stands"] + 0.3)]
    return ev
if SPEC:
    T = SPEC["T"]; CUTS = SPEC.get("cuts") or robot_cuts(T); EVENTS = [tuple(e) for e in SPEC["sfx"]] if SPEC.get("sfx") else robot_events(T)
elif V == "v1":
    T = V1T; CUTS = robot_cuts(T); EVENTS = robot_events(T)
elif V == "v3":
    T = json.load(open(os.path.join(HERE, CFG["timing"])))["T"]; CUTS = robot_cuts(T); EVENTS = robot_events(T)
else:
    tl = json.load(open(os.path.join(HERE, "timeline_v2.json")))
    CUTS = [s[0] for s in tl["shots"][1:]]
    EVENTS = [("pop", 3.25), ("spark", 10.9, 11.9), ("pop", 12.9), ("pop", 13.2), ("pop", 13.5), ("pop", 13.8), ("screw", 15.9, 17.8),
              ("spark", 17.75, 18.6), ("pop", 21.05), ("zip", 24.3), ("zip", 24.7), ("pop", 28.45), ("pop", 34.45), ("flip", 44.75),
              ("pop", 46.3), ("pop", 46.5), ("pop", 46.75), ("pop", 46.95), ("whir", 52.6, 57.3), ("pop", 57.7), ("click", 58.2),
              ("beep", 63.6), ("slide", 69.3), ("whir", 72.8, 80.6)]

# ------------------------------------------------------------------ captions
def chunks(words, max_words=3, max_chars=22):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        txt = " ".join(words[j]["w"] for j in cur)
        end_punct = w["w"][-1] in ".,?!:"
        nxt_len = len(txt) + 1 + len(words[i + 1]["w"]) if i + 1 < len(words) else 999
        if end_punct or len(cur) >= max_words or nxt_len > max_chars:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks(WORDS, 3 if CFG["style"] == "kinetic" else 4, 18 if CFG["style"] == "kinetic" else 24)
CH_T = [(WORDS[c[0]]["s"], c) for c in CH]

KEY = {"esp32": ORANGE, "brain": ORANGE, "bluetooth": ORANGE, "phone": ORANGE, "motors": ORANGE, "side": ORANGE, "driver": ORANGE,
       "speed": GREEN, "falls": GREEN, "batteries": ORANGE, "volt": ORANGE, "3.7": ORANGE, "power": YELLOW, "ground": ORANGE,
       "signal": ORANGE, "crashes": YELLOW, "tips": YELLOW, "mpu6050": ORANGE, "gyro": ORANGE, "sensor": ORANGE, "tilt": ORANGE,
       "hundreds": YELLOW, "forward?": RED, "catch": GREEN, "watch": ORANGE, "wobbles": YELLOW, "itself": GREEN, "stands": GREEN,
       "build": ORANGE, "wheels": ORANGE}
def clean(w): return w.strip('.,?!:"').lower()

def caption_at(t):
    cur = None
    for st, c in CH_T:
        if st <= t + 0.05: cur = c
    if cur is None: return None, None
    last = cur[-1]
    if t > WORDS[last]["e"] + 0.9 and (CH_T.index((WORDS[cur[0]]["s"], cur)) == len(CH_T) - 1): return None, None
    act = 0
    for k, i in enumerate(cur):
        if WORDS[i]["s"] <= t + 0.03: act = k
    return cur, act

# kinetic top labels (V1): (t0, t1, title, sub, color)
LAB1 = [(0.0, 4.0, "SMALLER THAN A MUG", None, ORANGE), (6.0, 10.9, "ESP32", "THE BRAIN", ORANGE), (8.9, 10.9, "ESP32", "TALKS TO YOUR PHONE · BLUETOOTH", ORANGE),
        (11.8, 13.85, "2 × N20 GEAR MOTORS", None, ORANGE), (15.3, 18.9, "TB6612 MOTOR DRIVER", None, ORANGE), (17.7, 18.9, "TB6612 MOTOR DRIVER", "CONTROLS SPEED ✓", ORANGE),
        (19.1, 22.2, "2 × LI-ION BATTERY", None, ORANGE), (26.6, 28.9, "TIPS OVER ⚠", None, RED), (28.9, 29.9, "⏪ REWIND", None, (30, 30, 30)),
        (30.8, 33.6, "MPU6050", "GYRO SENSOR", ORANGE), (33.7, 36.8, "FEELS EVERY TILT", None, ORANGE), (36.8, 38.0, "LEANING FORWARD ⚠", None, RED),
        (38.0, 40.0, "WHEELS CATCH IT ✓", None, GREEN), (41.4, 44.3, "STAYS UPRIGHT ✓", None, GREEN)]

C = dict(orange=ORANGE, green=GREEN, yellow=YELLOW, red=RED, black=(30, 30, 30), dark=(40, 40, 44), paper=(245, 242, 232))
colr = lambda c: C[c] if isinstance(c, str) else tuple(c)
V1_BIG = [dict(t0=20.24, t1=22.2, text="3.7 V", color="yellow", x=540, y=330, size=120, angle=-2),
          dict(t0=23.28, t1=25.0, text="POWER", color="red", x=250, y=330, size=44, angle=-1.5),
          dict(t0=23.88, t1=25.0, text="GROUND", color="dark", x=540, y=330, size=44, angle=1),
          dict(t0=24.48, t1=25.0, text="SIGNAL", color="yellow", x=830, y=330, size=44, angle=-1)]
if SPEC:
    LAB1 = [(l[0], l[1], l[2], l[3], colr(l[4])) for l in SPEC["labels"]]
    KEY = {k: colr(v) for k, v in SPEC["keywords"].items()}
    BIG = SPEC.get("big_tags", []); GRAPHS = SPEC.get("graphs", []); FOLLOW_T = SPEC["follow_t"]
else:
    BIG = V1_BIG; GRAPHS = [["pwm", 17.6, 19.0], ["gyro", 33.7, 36.8]]; FOLLOW_T = 44.35

# Part callouts pinned to the 3D parts (needs anchors.json from `scene.py --anchors`)
CALLOUTS = SPEC.get("callouts", []) if SPEC else []
ANCH = json.load(open(os.path.join(SPEC_DIR, SPEC["anchors"]))) if SPEC and SPEC.get("anchors") else None
def callout(im, t, t0, t1, part, text, color, side=None):
    if not ANCH: return
    a = ANCH["frames"].get(str(int(round(t * ANCH["fps"])) + 1), {}).get(part)
    if not a or not a[2]: return
    k = min(1.0, (t - t0) / 0.18, (t1 - t) / 0.12)
    if k <= 0: return
    px, py = a[0] * W, a[1] * H
    if not (40 < px < W - 40 and 120 < py < H - 120): return
    side = side or (-1 if px > W / 2 else 1)            # label goes toward the emptier side
    lx, ly = px + side * (150 + 40 * k), py - 120
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line([(px, py), (lx, ly)], fill=(255, 255, 255, int(235 * k)), width=5)
    d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=(255, 255, 255, int(255 * k)))
    d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(*colr(color), int(255 * k)))
    im.alpha_composite(lay)
    f = font(INTER + "Inter-Black.otf", int(50 * (0.85 + 0.15 * k)))
    tw = f.getbbox(text)[2] + 44
    cx = min(max(lx + side * tw / 2, tw / 2 + 20), W - tw / 2 - 20)
    tag(im, cx, ly - 45, text, colr(color), size=int(50 * (0.85 + 0.15 * k)), angle=0)

def graph_panel(im, t, kind, t0):
    x, y, w, h = 60, 560, 380, 220
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x, y, x + w, y + h], 22, fill=(20, 28, 34, 215))
    f = font(INTER + "Inter-Black.otf", 24)
    d.text((x + 22, y + 16), "PWM FROM ESP32" if kind == "pwm" else "GYRO · TILT", font=f, fill=(230, 235, 240))
    d.text((x + w - 80, y + 16), "LIVE", font=f, fill=(60, 220, 120))
    pts = []
    for k in range(120):
        u = k / 119; tt = t - t0 + u * 2.0
        if kind == "pwm":
            duty = min(0.85, 0.2 + 0.6 * (t - t0))
            v = 1.0 if (tt * 4) % 1.0 < duty else 0.0
        else:
            v = 0.5 + 0.35 * math.sin(tt * 6.5) * math.exp(-0.15 * (t - t0)) + 0.08 * math.sin(tt * 23)
        pts.append((x + 22 + u * (w - 44), y + h - 30 - v * (h - 90)))
    d.line(pts, fill=(60, 220, 120) if kind == "pwm" else (250, 214, 30), width=5, joint="curve")
    im.alpha_composite(lay)

def follow_card(im, t, t0):
    k = min(1.0, (t - t0) / 0.4)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = W // 2, int(420 - 60 * (1 - k))
    d.rounded_rectangle([cx - 300, cy - 120, cx + 300, cy + 120], 26, fill=(250, 246, 236, int(240 * k)))
    d.rounded_rectangle([cx - 250, cy - 85, cx - 180, cy - 15], 16, fill=ORANGE)
    d.text((cx - 233, cy - 84), "D", font=font(INTER + "Inter-Black.otf", 54), fill="white")
    d.text((cx - 160, cy - 82), "DrLi3d", font=font(INTER + "Inter-Black.otf", 58), fill=(25, 25, 30))
    following = t - t0 > 1.3
    bw = 260
    d.rounded_rectangle([cx - bw // 2, cy + 20, cx + bw // 2, cy + 85], 14, fill=(30, 30, 34) if following else ORANGE)
    txt = "FOLLOWING ✓" if following else "FOLLOW"
    f = font(INTER + "Inter-Black.otf", 36)
    d.text((cx - f.getbbox(txt)[2] // 2, cy + 30), txt, font=f, fill="white")
    im.alpha_composite(lay)
    tag(im, W / 2, 1700, "BUILD YOURS WITH DRLI3D · LINK IN PROFILE", YELLOW, fg=(20, 20, 20), size=34, angle=-1)

def draw_overlay(im, t):
    if CFG["style"] == "kinetic":
        channel_pill(im)
        labs = [l for l in LAB1 if l[0] <= t < l[1]]
        if labs:
            t0, t1, title, sub, col = labs[-1]
            h = tag(im, W / 2, 175, title, col, size=58, angle=-1.5)
            if sub: tag(im, W / 2, 175 + h - 18, sub, (245, 242, 232), fg=(30, 30, 30), size=34, angle=1.0, fnt=INTER + "Inter-Bold.otf")
        for b in BIG:
            if b["t0"] <= t < b["t1"]:
                c = colr(b["color"]); dark_txt = b["color"] in ("yellow", "paper")
                tag(im, b.get("x", 540), b.get("y", 330), b["text"], c, fg=(20, 20, 20) if dark_txt else (255, 255, 255),
                    size=b.get("size", 60), angle=b.get("angle", -1.5))
        for c in CALLOUTS:
            if c[0] <= t < c[1]: callout(im, t, *c)
        for kind, g0, g1 in GRAPHS:
            if g0 <= t < g1: graph_panel(im, t, kind, g0)
        if t >= FOLLOW_T: follow_card(im, t, FOLLOW_T)
        if t < FOLLOW_T - 0.05:
            cur, act = caption_at(t)
            if cur:
                ws = [WORDS[i]["w"].strip('.,?!:"') for i in cur]
                cols = {k: KEY[clean(WORDS[i]["w"])] for k, i in enumerate(cur) if clean(WORDS[i]["w"]) in KEY}
                kinetic_caption(im, ws, act, cols)
    else:
        cur, act = caption_at(t)
        if cur:
            txt = " ".join(WORDS[i]["w"] for i in cur)
            mono_caption(im, txt)
        if V == "v2":
            if 58.6 <= t < 62.8: mono_caption(im, "6 × 3.7 V", y=430)
            if 72.8 <= t:
                mono_brand(im, y=330)
                if t > 75.1: mono_caption(im, 'Comment "DRONE"', y=440)
        if V == "v3":
            T3 = T
            if T3["end"] <= t:
                mono_brand(im, y=330)
                if t > T3["end"] + 0.15: mono_caption(im, 'Comment "ROBOT"', y=440)

# ------------------------------------------------------------------ audio
SR = 48000
def synth_audio(dur):
    n = int(dur * SR); rng = np.random.default_rng(3)
    out = np.zeros((n, 2), np.float32)
    def add(sig, t, gain=1.0, pan=0.0):
        i0 = int(t * SR)
        if i0 >= n: return
        sig = sig[: n - i0] * gain
        out[i0:i0 + len(sig), 0] += sig * (1 - pan) ; out[i0:i0 + len(sig), 1] += sig * (1 + pan)
    def lp(x, a):  # one-pole lowpass
        y = np.empty_like(x); acc = 0.0
        for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
        return y
    def lp_fast(x, cutoff):
        from numpy.fft import rfft, irfft, rfftfreq
        X = rfft(x); f = rfftfreq(len(x), 1 / SR); X[f > cutoff] *= 0.0; X[f < 30] = 0
        return irfft(X, len(x)).astype(np.float32)
    def bp_fast(x, lo, hi):
        from numpy.fft import rfft, irfft, rfftfreq
        X = rfft(x); f = rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0
        return irfft(X, len(x)).astype(np.float32)
    # room tone: brown-ish noise, gentle
    room = lp_fast(rng.standard_normal(n).astype(np.float32), 900)
    room /= np.abs(room).max() + 1e-9
    out[:, 0] += room * 0.010; out[:, 1] += np.roll(room, 997) * 0.010
    # soft ambient pad for the blueprint versions (like reference 2's continuous bed)
    if CFG["style"] == "mono":
        tt = np.arange(n) / SR
        chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
        pad = np.zeros(n, np.float32)
        for ci in range(int(dur / 4) + 1):
            a, b = ci * 4 * SR, min(n, (ci * 4 + 4.6) * SR)
            a, b = int(a), int(b)
            if a >= n: break
            seg = tt[a:b] - tt[a]
            env = np.minimum(1, seg / 1.2) * np.minimum(1, (seg[-1] - seg + 1e-3) / 0.8)
            for fq in chords[ci % 4]:
                pad[a:b] += (np.sin(2 * np.pi * fq * seg) + 0.3 * np.sin(2 * np.pi * fq * 2 * seg)) * env
        pad = lp_fast(pad, 1800); pad /= np.abs(pad).max() + 1e-9
        out[:, 0] += pad * 0.035; out[:, 1] += pad * 0.035
    # whooshes on every cut
    for c in CUTS:
        L = int(0.45 * SR); s = rng.standard_normal(L).astype(np.float32)
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        w = bp_fast(s, 300, 3500) * env
        add(w / (np.abs(w).max() + 1e-9), max(0, c - 0.22), 0.07, pan=random.uniform(-0.3, 0.3))
    for ev in EVENTS:
        kind, t0 = ev[0], ev[1]
        if kind == "pop":
            L = int(0.12 * SR); tt = np.arange(L) / SR
            s = np.sin(2 * np.pi * (180 - 600 * tt) * tt) * np.exp(-tt * 35) + 0.4 * rng.standard_normal(L) * np.exp(-tt * 90)
            add(s.astype(np.float32), t0, 0.16)
        elif kind == "click":
            L = int(0.05 * SR); tt = np.arange(L) / SR
            add((rng.standard_normal(L) * np.exp(-tt * 200)).astype(np.float32), t0, 0.12)
        elif kind == "zip":
            L = int(0.35 * SR); s = bp_fast(rng.standard_normal(L).astype(np.float32), 2000, 7000) * np.linspace(1, 0.2, L)
            add(s / (np.abs(s).max() + 1e-9), t0, 0.05)
        elif kind in ("whir", "screw", "rewind"):
            t1 = ev[2]; L = int((t1 - t0) * SR); tt = np.arange(L) / SR
            base = 140 if kind == "whir" else (90 if kind == "screw" else 300)
            ramp = np.minimum(1, tt / 0.4) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.3)
            fq = base * (1 + 0.8 * np.minimum(1, tt / 0.8)) if kind != "rewind" else 600 - 400 * tt / max(tt[-1], 1e-3)
            ph = 2 * np.pi * np.cumsum(fq) / SR
            s = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * ramp + 0.15 * rng.standard_normal(L) * ramp
            s = lp_fast(s.astype(np.float32), 2500)
            add(s / (np.abs(s).max() + 1e-9), t0, 0.05 if kind == "whir" else 0.06)
        elif kind == "crash":
            L = int(0.6 * SR); tt = np.arange(L) / SR
            s = np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 9) + 0.6 * rng.standard_normal(L) * np.exp(-tt * 18)
            add(lp_fast(s.astype(np.float32), 4000), t0, 0.35)
        elif kind == "spark":
            t1 = ev[2]; L = int((t1 - t0) * SR)
            s = rng.standard_normal(L).astype(np.float32) * (rng.random(L) < 0.004) * 6
            s = bp_fast(s + 0.05 * rng.standard_normal(L).astype(np.float32), 1500, 9000)
            add(s / (np.abs(s).max() + 1e-9), t0, 0.12)
        elif kind == "beep":
            L = int(0.25 * SR); tt = np.arange(L) / SR
            add((np.sin(2 * np.pi * 2400 * tt) * np.minimum(1, (tt[-1] - tt) / 0.02)).astype(np.float32), t0, 0.05)
        elif kind in ("slide", "whoosh_up", "flip"):
            L = int(0.5 * SR); s = bp_fast(rng.standard_normal(L).astype(np.float32), 200, 2500) * np.sin(np.linspace(0, np.pi, L))
            add(s / (np.abs(s).max() + 1e-9), t0, 0.09)
        elif kind == "ding":
            L = int(1.2 * SR); tt = np.arange(L) / SR
            add((np.sin(2 * np.pi * 1318.5 * tt) + 0.5 * np.sin(2 * np.pi * 1975.5 * tt)).astype(np.float32) * np.exp(-tt * 4), t0, 0.05)
    return out

def mix(path_out):
    dur = CFG["end"]
    bed = synth_audio(dur)
    bed_path = os.path.join(OUTDIR, f"{V}_bed.wav")
    import wave
    pcm = (np.clip(bed, -1, 1) * 32767).astype(np.int16)
    with wave.open(bed_path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, CFG["voice"]), "-i", bed_path, "-filter_complex",
                    "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,highpass=f=70[v];"
                    "[1:a]volume=1.0[b];[v][b]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.2:LRA=9[a]",
                    "-map", "[a]", "-t", str(dur), "-ar", "48000", path_out], check=True)

OUT_SCALE = int(os.environ.get("OUT_SCALE", "1"))   # 2 = 4K vertical (2160x3840)
OW, OH = W * OUT_SCALE, H * OUT_SCALE

def make_frame(fn, t, vign=None, black=None):
    src = Image.open(fn).convert("RGB")
    sharp_src = src.width >= OW  # rendered at (or above) output size: no upscale blur
    im = src.resize((OW, OH), Image.LANCZOS)
    if not sharp_src: im = im.filter(ImageFilter.UnsharpMask(radius=2 * OUT_SCALE, percent=40, threshold=2))
    else: im = im.filter(ImageFilter.UnsharpMask(radius=1.2 * OUT_SCALE, percent=25, threshold=2))
    if vign is not None: im = Image.composite(im, black, vign)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_overlay(lay, t)
    if OUT_SCALE != 1: lay = lay.resize((OW, OH), Image.LANCZOS)
    im = im.convert("RGBA"); im.alpha_composite(lay)
    return im.convert("RGB")

def render_video():
    frames_dir = os.path.join(HERE, CFG["frames"])
    files = sorted(f for f in os.listdir(frames_dir) if f.endswith(".jpg"))
    audio = os.path.join(OUTDIR, f"{V}_audio.wav"); mix(audio)
    out = os.path.join(OUTDIR, f"DrLi3d_{V}{'_4K' if OUT_SCALE == 2 else ''}.mp4")
    crf = "16" if OUT_SCALE == 2 else "18"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-c:v", "libx264", "-preset", "slow" if OUT_SCALE == 2 else "medium", "-crf", crf,
                          "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    vign = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vign)
    for k in range(60):
        dv.rectangle([k * 6, k * 10, W - k * 6, H - k * 10], outline=int(255 * (k / 60) ** 0.5))
    vign = vign.filter(ImageFilter.GaussianBlur(60)).point(lambda v: 150 + v * 105 // 255).resize((OW, OH), Image.BILINEAR)
    black = Image.new("RGB", (OW, OH), (0, 0, 0))
    for i, fn in enumerate(files):
        p.stdin.write(make_frame(os.path.join(frames_dir, fn), i / FPS, vign, black).tobytes())
        if i % 200 == 0: print(V, "frame", i, "/", len(files), flush=True)
    p.stdin.close(); p.wait()
    print("wrote", out)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--preview":
        frames_dir = os.path.join(HERE, CFG["frames"])
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            fn = os.path.join(frames_dir, f"f_{int(round(tt * FPS)) + 1:04d}.jpg")
            if len(sys.argv) > 4: fn = sys.argv[4]  # preview an arbitrary frame file
            make_frame(fn, tt).save(os.path.join(OUTDIR, f"{V}_prev_{tt}.jpg"), quality=92)
    elif len(sys.argv) > 2 and sys.argv[2] == "--audio":
        mix(os.path.join(OUTDIR, f"{V}_audio.wav"))
    else:
        render_video()
