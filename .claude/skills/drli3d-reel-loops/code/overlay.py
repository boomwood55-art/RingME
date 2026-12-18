import os
"""2D overlay renderer for DrLi3d shorts (works on 1080x1920 canvases).
Style A ('kinetic'): heavy uppercase captions, active word in a colored tag, upcoming words dim,
                    orange title tag + paper sub-tag at top, small channel pill.
Style B ('mono'):   clean white monospace captions with soft shadow, 2-4 words per chunk."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random

W, H = 1080, 1920
INTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts") + os.sep
MONO = INTER + "JetBrainsMono-Bold.ttf"
ORANGE = (255, 106, 26); GREEN = (22, 160, 80); YELLOW = (250, 214, 30); RED = (226, 59, 46)
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def _shadow_text(base, xy, text, f, fill, shadow=(0, 0, 0), blur=6, alpha=170, stroke=0, stroke_fill=None):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((xy[0] + 3, xy[1] + 5), text, font=f, fill=(*shadow, alpha), stroke_width=stroke, stroke_fill=(*shadow, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)
    d = ImageDraw.Draw(base)
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill or fill)

def tag(base, cx, y, text, bg, fg=(255, 255, 255), size=52, angle=0.0, pad=(26, 14), fnt=None, center=True):
    """Rounded label box (slightly rotated like a sticker)."""
    f = font(fnt or INTER + "Inter-Black.otf", size)
    tw, th = f.getbbox(text)[2], f.getbbox(text)[3]
    bw, bh = tw + pad[0] * 2, th + pad[1] * 2
    lay = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 20, 20 + bw, 20 + bh], 10, fill=(*bg, 255))
    d.text((20 + pad[0], 20 + pad[1] - f.getbbox(text)[1] // 2), text, font=f, fill=fg)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([24, 28, 24 + bw, 28 + bh], 10, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    sh.alpha_composite(lay)
    sh = sh.rotate(angle, resample=Image.BICUBIC, expand=True)
    x = int(cx - sh.width / 2) if center else int(cx)
    base.alpha_composite(sh, (x, int(y)))
    return sh.height

def channel_pill(base, name="DrLi3d", y=110):
    f = font(INTER + "Inter-Bold.otf", 30)
    tw = f.getbbox(name)[2]
    bw = tw + 90
    x = (W - bw) // 2
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x, y, x + bw, y + 56], 28, fill=(255, 255, 255, 235))
    d.rounded_rectangle([x + 10, y + 9, x + 48, y + 47], 10, fill=ORANGE)
    d.text((x + 20, y + 9), "D", font=font(INTER + "Inter-Black.otf", 30), fill="white")
    d.text((x + 60, y + 10), name, font=f, fill=(25, 25, 30))
    base.alpha_composite(lay)

def kinetic_caption(base, words, active, colors=None, y=1330):
    """words: list of strings on screen (1-3), active: index currently spoken; colors: per-word highlight."""
    colors = colors or {}
    f = font(INTER + "Inter-Black.otf", 84)
    gap = 26
    widths = [f.getbbox(w.upper())[2] + (40 if i in colors and i <= active else 0) for i, w in enumerate(words)]
    total = sum(widths) + gap * (len(words) - 1)
    x = (W - total) // 2
    for i, w in enumerate(words):
        t = w.upper()
        if i in colors and i <= active:
            tag(base, x, y - 30, t, colors[i], size=84, angle=random.Random(hash(w)).uniform(-2.5, 2.5), pad=(20, 8), center=False)
        else:
            fill = (255, 255, 255, 255) if i <= active else (255, 255, 255, 120)
            _shadow_text(base, (x, y), t, f, fill, stroke=4, stroke_fill=(20, 20, 20, 255) if i <= active else (60, 60, 60, 120))
            if i == active:
                d = ImageDraw.Draw(base); d.rounded_rectangle([x, y + 100, x + widths[i], y + 108], 4, fill=ORANGE)
        x += widths[i] + gap

def mono_caption(base, text, y=1190):
    f = font(MONO, 62)
    tw = f.getbbox(text)[2]
    _shadow_text(base, ((W - tw) // 2, y), text, f, (255, 255, 255, 255), blur=8, alpha=200)

def mono_brand(base, name="DRLI3D", y=980):
    f = font(MONO, 66)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = f.getbbox(name)[2]; x = (W - tw - 90) // 2
    d.rounded_rectangle([x, y, x + 70, y + 70], 16, fill=(24, 150, 160))
    d.text((x + 18, y + 2), "D", font=font(INTER + "Inter-Black.otf", 56), fill="white")
    base.alpha_composite(lay)
    _shadow_text(base, (x + 90, y - 2), name, f, (255, 255, 255, 255))

def finish(base_rgb_path, out_path, draw_fn, grade=None):
    im = Image.open(base_rgb_path).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    draw_fn(im)
    im.convert("RGB").save(out_path, quality=93)
