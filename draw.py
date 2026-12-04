#!/usr/bin/env python3
"""Render the news-image-20261204 front page (1024x1024) with PIL.

Build-time renderer only: the entrypoint main.py copies the rendered
entry.png to /output. Run: python3 draw.py  -> writes entry.png here.
Stories (all verified against live primary sources on 4 Dec 2026):
  1. Russian strikes on Kyiv enter a third day, Thu 3 Dec (Reuters,
     Malay Mail): mall strike kills 4, at least 10 dead in the capital
     that day; Germany summons Russia's ambassador.
  2. Kim Jong Un returns home Fri 4 Dec after his first state visit to
     China in more than four decades (Reuters/KCNA).
  3. Nvidia CEO Jensen Huang grilled by the US Senate, Thu 3 Dec
     (Reuters/USA Today): admits Nvidia chips are being smuggled to
     China; 3+ hours of bipartisan questioning.
  4. Maria Ressa finishes testifying Thu 3 Dec at Duterte's ICC trial;
     court resumes Fri 4 Dec with the second witness (Asia Today).
  5. Magnitude 5.5 earthquake hits Turkey's Corum province, Thu 3 Dec
     (Reuters/AFAD): felt in Ankara, no casualties reported.
Everything is drawn programmatically; no external images.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (246, 244, 239)
NAVY = (16, 41, 75)
INK = (18, 28, 43)
SLATE = (52, 66, 84)
GOLD = (201, 162, 39)

FONT_DIR = "/usr/share/fonts/truetype/noto"
FALLBACK_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    for d in (FONT_DIR, FALLBACK_DIR):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


BLACK = "NotoSans-CondensedBlack.ttf"
CBOLD = "NotoSans-CondensedBold.ttf"
BOLD = "NotoSans-Bold.ttf"
REG = "NotoSans-Regular.ttf"


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, f, max_w, max_lines, min_size, start_size):
    """Shrink font until wrapped text fits max_w and max_lines."""
    size = start_size
    while size > min_size:
        ff = font(f, size)
        lines = wrap(draw, text, ff, max_w)
        if len(lines) <= max_lines and all(
            text_w(draw, ln, ff) <= max_w for ln in lines
        ):
            return ff, lines
        size -= 2
    ff = font(f, size)
    return ff, wrap(draw, text, ff, max_w)[:max_lines]


def draw_block(draw, x, y, max_w, text, fname, start, color, leading, max_lines=3):
    ff, lines = fit_lines(draw, text, fname, max_w, max_lines, 14, start)
    for ln in lines:
        draw.text((x, y), ln, font=ff, fill=color)
        y += int(ff.size * leading)
    return y


def starburst(draw, cx, cy, r_out, r_in, n, fill, outline=None):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill, outline=outline)


def puff(draw, cx, cy, r, fill):
    for dx, dy, rr in ((-r, r // 3, r), (0, -r // 3, int(r * 1.15)),
                       (r, r // 3, r), (-r // 2, -r // 2, int(r * 0.8)),
                       (r // 2, -r // 2, int(r * 0.8))):
        draw.ellipse((cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr),
                     fill=fill)


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- masthead
d.rounded_rectangle((24, 24, 1000, 168), radius=10, fill=NAVY)
f_mast = font(BLACK, 96)
t = "WORLD NEWS"
d.text(((W - text_w(d, t, f_mast)) / 2, 36), t, font=f_mast, fill=(255, 255, 255))
f_date = font(CBOLD, 34)
t = "F R I D A Y   4   D E C E M B E R   2 0 2 6"
d.text(((W - text_w(d, t, f_date)) / 2, 128), t, font=f_date, fill=(255, 214, 120))
d.line((24, 176, 1000, 176), fill=GOLD, width=4)

# ---------------------------------------------------------------- lead panel: Kyiv
d.rounded_rectangle((24, 188, 1000, 464), radius=14, fill=(188, 211, 234))
# illustration: skyline + blast + shopping mall
bx0, by0, bx1, by1 = 48, 212, 330, 440
# blast
starburst(d, 150, 268, 62, 30, 12, fill=(255, 176, 32), outline=(214, 110, 0))
starburst(d, 150, 268, 34, 16, 12, fill=(255, 226, 120))
# smoke
puff(d, 235, 252, 20, (120, 128, 140))
puff(d, 265, 288, 16, (140, 148, 158))
# skyline silhouettes
for x0, w, h in ((56, 52, 96), (116, 44, 128), (168, 58, 84),
                 (234, 46, 118), (288, 36, 72)):
    d.rectangle((x0, by1 - h, x0 + w, by1), fill=(38, 54, 78))
    for wy in range(by1 - h + 12, by1 - 8, 18):
        for wx in range(x0 + 8, x0 + w - 6, 16):
            d.rectangle((wx, wy, wx + 6, wy + 8), fill=(255, 214, 120))
# shopping mall: wide low block with a sign and awning, right side
d.rectangle((196, by1 - 64, 322, by1), fill=(96, 110, 128))
d.rectangle((196, by1 - 64, 322, by1 - 48), fill=(70, 84, 102))
for i in range(4):
    d.polygon([(196 + i * 32, by1 - 48), (196 + i * 32 + 16, by1 - 48),
               (196 + i * 32 + 24, by1 - 34), (196 + i * 32 + 8, by1 - 34)],
              fill=(214, 48, 49) if i % 2 == 0 else (255, 255, 255))
d.text((214, by1 - 62), "MALL", font=font(BOLD, 12), fill=(255, 255, 255))
# lead text
tx = 356
d.text((tx, 206), "E U R O P E  ·  W A R  I N  U K R A I N E",
       font=font(BOLD, 17), fill=(150, 40, 30))
y = draw_block(d, tx, 232, 620, "KYIV HIT AGAIN AS STRIKES ENTER THIRD DAY",
               CBOLD, 62, NAVY, 0.98, max_lines=2)
draw_block(d, tx, y + 14, 620,
           "Mall strike kills 4; at least 10 dead in the capital on "
           "Thursday — Germany summons Moscow's envoy",
           REG, 27, SLATE, 1.15, max_lines=3)

# ---------------------------------------------------------------- panels
PANELS = [
    # (x0, y0, fill, kicker, kicker_color, headline, sub, draw_fn)
    (24, 480, (246, 215, 210), "A S I A", (150, 40, 30),
     "KIM HEADS HOME AFTER CHINA VISIT",
     "First state visit by a N. Korean leader in 44 years; ties to a "
     "\"new higher stage\"",
     "train"),
    (520, 480, (221, 216, 238), "T E C H", (70, 50, 130),
     "NVIDIA CHIEF GRILLED OVER CHINA CHIPS",
     "Senate grills Jensen Huang for 3+ hours; he admits chips are "
     "smuggled to China",
     "chip"),
    (24, 748, (207, 227, 238), "J U S T I C E", (20, 80, 120),
     "RESSA FINISHES AT DUTERTE TRIAL",
     "Nobel laureate ends 3 days on the stand at The Hague; trial "
     "resumes Friday",
     "court"),
    (520, 748, (247, 227, 192), "N A T U R E", (146, 96, 20),
     "5.5 QUAKE SHAKES CENTRAL TURKEY",
     "Corum tremor felt in Ankara; no casualties reported",
     "quake"),
]


def draw_train(ix, iy):
    # armoured train, side view, on rails
    d.rounded_rectangle((ix, iy + 52, ix + 148, iy + 118), radius=10,
                        fill=(20, 77, 46))
    d.rectangle((ix, iy + 52, ix + 148, iy + 66), fill=(16, 60, 36))
    for i in range(3):
        d.rounded_rectangle((ix + 14 + i * 46, iy + 74, ix + 48 + i * 46, iy + 100),
                            radius=4, fill=(190, 220, 235))
    d.ellipse((ix + 128, iy + 84, ix + 142, iy + 98), fill=(255, 240, 160))
    for i in range(3):
        d.ellipse((ix + 22 + i * 48, iy + 118, ix + 42 + i * 48, iy + 138),
                  fill=(30, 30, 30))
    d.line((ix - 6, iy + 142, ix + 154, iy + 142), fill=(90, 90, 90), width=4)
    # two small flags above the train
    d.line((ix + 20, iy + 8, ix + 20, iy + 52), fill=(60, 60, 60), width=3)
    d.rectangle((ix + 20, iy + 8, ix + 56, iy + 32), fill=(222, 41, 16))
    d.ellipse((ix + 26, iy + 14, ix + 34, iy + 22), fill=(255, 222, 0))
    d.line((ix + 96, iy + 8, ix + 96, iy + 52), fill=(60, 60, 60), width=3)
    d.rectangle((ix + 96, iy + 8, ix + 132, iy + 32), fill=(255, 255, 255),
                outline=(60, 60, 60))
    d.rectangle((ix + 96, iy + 8, ix + 132, iy + 16), fill=(0, 66, 166))
    d.rectangle((ix + 96, iy + 24, ix + 132, iy + 32), fill=(0, 66, 166))


def draw_chip(ix, iy):
    # AI chip under a magnifier, with a capitol dome behind
    # capitol dome
    d.polygon([(ix + 52, iy + 30), (ix + 78, iy + 6), (ix + 104, iy + 30)],
              fill=(200, 200, 205))
    d.rectangle((ix + 56, iy + 30, ix + 100, iy + 40), fill=(180, 180, 185))
    d.line((ix + 78, iy + 0, ix + 78, iy + 8), fill=(120, 120, 125), width=3)
    # chip
    d.rounded_rectangle((ix + 34, iy + 56, ix + 122, iy + 136), radius=10,
                        fill=(38, 48, 66))
    for px in (ix + 48, ix + 70, ix + 92, ix + 112):
        d.line((px, iy + 46, px, iy + 56), fill=(120, 130, 150), width=3)
        d.line((px, iy + 136, px, iy + 146), fill=(120, 130, 150), width=3)
    f_ai = font(BOLD, 34)
    d.text((ix + 56, iy + 80), "AI", font=f_ai, fill=(255, 255, 255))
    # magnifier ring over the chip's corner
    d.ellipse((ix + 104, iy + 96, ix + 150, iy + 142), outline=(255, 176, 32),
              width=6)
    d.line((ix + 142, iy + 134, ix + 158, iy + 152), fill=(255, 176, 32),
           width=6)


def draw_court(ix, iy):
    # courthouse: pediment, columns, gavel
    d.polygon([(ix + 8, iy + 52), (ix + 78, iy + 8), (ix + 148, iy + 52)],
              fill=(120, 128, 140))
    d.ellipse((ix + 70, iy + 22, ix + 86, iy + 38), fill=(201, 162, 39))
    for cx in (ix + 22, ix + 56, ix + 100, ix + 134):
        d.rectangle((cx, iy + 56, cx + 12, iy + 128), fill=(240, 240, 238))
    d.rectangle((ix + 8, iy + 128, ix + 148, iy + 140), fill=(96, 104, 116))
    # gavel, bottom right
    d.line((ix + 108, iy + 116, ix + 142, iy + 148), fill=(120, 72, 32),
           width=6)
    d.rounded_rectangle((ix + 96, iy + 104, ix + 124, iy + 124), radius=5,
                        fill=(90, 54, 24))


def draw_quake(ix, iy):
    # cracked ground, leaning buildings, seismograph line
    # seismograph trace
    pts = [(ix, iy + 26), (ix + 20, iy + 26), (ix + 28, iy + 10),
           (ix + 36, iy + 44), (ix + 44, iy + 18), (ix + 52, iy + 34),
           (ix + 60, iy + 26), (ix + 80, iy + 26), (ix + 88, iy + 8),
           (ix + 96, iy + 46), (ix + 104, iy + 20), (ix + 112, iy + 32),
           (ix + 120, iy + 26), (ix + 152, iy + 26)]
    d.line(pts, fill=(150, 40, 30), width=4)
    # two leaning buildings
    d.polygon([(ix + 12, iy + 60), (ix + 52, iy + 66), (ix + 56, iy + 140),
               (ix + 16, iy + 140)], fill=(120, 96, 66))
    d.polygon([(ix + 96, iy + 72), (ix + 136, iy + 66), (ix + 132, iy + 140),
               (ix + 92, iy + 140)], fill=(96, 76, 52))
    for wy in range(iy + 76, iy + 136, 18):
        d.rectangle((ix + 24, wy, ix + 32, wy + 8), fill=(255, 214, 120))
        d.rectangle((ix + 108, wy, ix + 116, wy + 8), fill=(255, 214, 120))
    # cracked ground
    d.line([(ix, iy + 140), (ix + 52, iy + 150), (ix + 88, iy + 142),
            (ix + 120, iy + 152), (ix + 156, iy + 144)],
           fill=(60, 50, 40), width=5)


DRAW_FN = {"train": draw_train, "chip": draw_chip,
           "court": draw_court, "quake": draw_quake}

for (x0, y0, fill, kicker, kcol, head, sub, kind) in PANELS:
    d.rounded_rectangle((x0, y0, x0 + 480, y0 + 248), radius=14, fill=fill)
    DRAW_FN[kind](x0 + 16, y0 + 52)
    tx = x0 + 180
    d.text((tx, y0 + 18), kicker, font=font(BOLD, 15), fill=kcol)
    y = draw_block(d, tx, y0 + 44, 480 - 180 - 20, head, CBOLD, 37, INK, 1.0,
                   max_lines=2)
    draw_block(d, tx, y + 10, 480 - 180 - 20, sub, REG, 20, SLATE, 1.15,
               max_lines=3)

# ---------------------------------------------------------------- footer
f_src = font(REG, 14)
t = "Sources: Reuters · KCNA · USA Today · Asia Today — as reported on 4 December 2026"
d.text(((W - text_w(d, t, f_src)) / 2, 1006), t, font=f_src, fill=(110, 110, 105))

img.save("entry.png", optimize=True)
print("saved entry.png", os.path.getsize("entry.png"), "bytes")
