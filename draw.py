#!/usr/bin/env python3
"""Render the 4 December 2026 world-news poster as ``entry.png``.

Draws a one-page newspaper poster (1024 x 1024) with Pillow: a navy
masthead, one lead story panel (Kyiv strikes) and four smaller panels
(Kim's China visit, the Nvidia Senate hearing, Ressa at the ICC trial,
the Turkey earthquake). Every shape and letter is drawn
programmatically; no external images are used. Story facts come from
SOURCES.md in this folder.

Usage: ``python3 draw.py`` — writes ``entry.png`` next to this file.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
OUT_NAME = "entry.png"
MAX_BYTES = 1_048_576

# ---- palette -------------------------------------------------------
PAPER = (246, 241, 230)
NAVY = (14, 42, 78)
NAVY_SOFT = (30, 58, 95)
GOLD = (232, 182, 76)
INK = (28, 32, 40)
MUTED = (74, 84, 96)
LEAD_BG = (201, 220, 240)
PINK_BG = (251, 227, 221)
LILAC_BG = (230, 226, 245)
PALE_BG = (215, 232, 245)
SAND_BG = (251, 238, 203)
RED_KICKER = (164, 30, 34)
GREY_TEXT = (110, 110, 105)

FONT_DIR = "/usr/share/fonts/truetype"
BOLD_PATHS = (
    f"{FONT_DIR}/liberation/LiberationSans-Bold.ttf",
    f"{FONT_DIR}/dejavu/DejaVuSans-Bold.ttf",
)
PLAIN_PATHS = (
    f"{FONT_DIR}/liberation/LiberationSans-Regular.ttf",
    f"{FONT_DIR}/dejavu/DejaVuSans.ttf",
)


def _pick(paths):
    for path in paths:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(f"no usable font found among {paths}")


def bold(size):
    return ImageFont.truetype(_pick(BOLD_PATHS), size)


def plain(size):
    return ImageFont.truetype(_pick(PLAIN_PATHS), size)


# ---- text helpers --------------------------------------------------
def wrap_text(text, font, width):
    """Greedy word wrap returning a list of lines fitting ``width``."""
    words = text.split()
    lines, current = [], ""
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    for word in words:
        trial = f"{current} {word}".strip()
        if probe.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_size(text, start, smallest, width, max_lines, use_bold=True):
    """Largest font size (<= ``start``) whose wrap of ``text`` fits
    in ``max_lines`` lines at ``width``. Returns (size, font)."""
    size = start
    while size > smallest:
        font = bold(size) if use_bold else plain(size)
        if len(wrap_text(text, font, width)) <= max_lines:
            return size, font
        size -= 1
    font = bold(smallest) if use_bold else plain(smallest)
    return smallest, font


def spaced_text(canvas, centre_x, top, text, font, fill, gap=6):
    """Draw ``text`` centred, with extra tracking between letters."""
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    widths = [probe.textlength(ch, font=font) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = centre_x - total / 2
    for ch, w in zip(text, widths):
        canvas.text((x, top), ch, font=font, fill=fill)
        x += w + gap


def block(canvas, x, y, lines, font, fill, leading):
    """Draw wrapped lines starting at (x, y); return the y below them."""
    for line in lines:
        canvas.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


# ---- little pictures -----------------------------------------------
def burst(canvas, cx, cy, outer, inner, points, fill):
    """A starburst polygon (explosion) centred at (cx, cy)."""
    verts = []
    for i in range(points * 2):
        radius = outer if i % 2 == 0 else inner
        angle = math.pi * i / points - math.pi / 2
        verts.append((cx + radius * math.cos(angle),
                      cy + radius * math.sin(angle)))
    canvas.polygon(verts, fill=fill)


def windows(canvas, x, y, w, h, cols, rows, colour=(252, 214, 110)):
    """A grid of lit windows inside a building rectangle."""
    step_x = w / (cols + 1)
    step_y = h / (rows + 1)
    for c in range(1, cols + 1):
        for r in range(1, rows + 1):
            wx = x + c * step_x - 4
            wy = y + r * step_y - 5
            canvas.rectangle([wx, wy, wx + 8, wy + 10], fill=colour)


def kyiv_art(canvas, x0, y0, x1, y1):
    """Skyline under an explosion, smoke, and a mall with a striped awning."""
    burst(canvas, 150, 245, 62, 30, 12, (245, 158, 40))
    burst(canvas, 150, 245, 42, 20, 12, (252, 214, 110))
    for sx, sy, r in ((235, 225, 26), (262, 248, 20), (215, 255, 18)):
        canvas.ellipse([sx - r, sy - r * 0.7, sx + r, sy + r * 0.7],
                       fill=(128, 128, 128))
    for bx, by, bw, bh in ((52, 330, 52, 115), (112, 288, 52, 157),
                           (172, 332, 48, 113)):
        canvas.rectangle([bx, by, bx + bw, by + bh], fill=NAVY_SOFT)
        windows(canvas, bx, by, bw, bh, 3, 5)
    # Mall: low grey block, red/white striped awning, MALL sign.
    canvas.rectangle([228, 382, 322, 445], fill=(96, 104, 116))
    for i in range(5):
        stripe = (196, 38, 44) if i % 2 == 0 else (240, 240, 240)
        sx = 228 + i * 19
        canvas.polygon([(sx, 382), (sx + 19, 382), (sx + 14, 398),
                        (sx + 5, 398)], fill=stripe)
    canvas.text((252, 402), "MALL", font=bold(15), fill=(255, 255, 255))


def train_art(canvas, x0, y0, x1, y1):
    """Green train under two flags (China red, North Korea blue/white)."""
    for px, flag in ((52, "china"), (128, "korea")):
        canvas.line([px, y0 + 8, px, y0 + 78], fill=(60, 60, 60), width=3)
        if flag == "china":
            canvas.rectangle([px, y0 + 8, px + 46, y0 + 32], fill=(222, 41, 16))
            canvas.ellipse([px + 8, y0 + 14, px + 18, y0 + 24],
                           fill=(255, 222, 0))
        else:
            canvas.rectangle([px, y0 + 8, px + 46, y0 + 32], fill=(255, 255, 255))
            canvas.rectangle([px, y0 + 8, px + 46, y0 + 15], fill=(36, 84, 180))
            canvas.rectangle([px, y0 + 25, px + 46, y0 + 32], fill=(36, 84, 180))
    canvas.rounded_rectangle([x0, y0 + 82, x1, y0 + 148], radius=10,
                             fill=(29, 92, 63))
    for wx in (x0 + 18, x0 + 66, x0 + 114):
        canvas.rounded_rectangle([wx, y0 + 96, wx + 34, y0 + 122], radius=4,
                                 fill=(178, 216, 235))
    canvas.ellipse([x0 + 122, y0 + 118, x0 + 136, y0 + 132], fill=(252, 214, 110))
    for cx in (x0 + 30, x0 + 82, x0 + 134):
        canvas.ellipse([cx - 11, y0 + 148, cx + 11, y0 + 170], fill=(30, 30, 30))
    canvas.line([x0 - 8, y0 + 176, x1 + 8, y0 + 176], fill=(60, 60, 60), width=4)


def chip_art(canvas, x0, y0, x1, y1):
    """AI chip with pins, a magnifier, and a small grey dome above."""
    canvas.polygon([(x0 + 55, y0 + 6), (x0 + 105, y0 + 6), (x0 + 80, y0 + 26)],
                   fill=(150, 150, 150))
    canvas.rectangle([x0 + 50, y0 + 26, x0 + 110, y0 + 40], fill=(150, 150, 150))
    canvas.rounded_rectangle([x0 + 28, y0 + 62, x0 + 132, y0 + 166], radius=12,
                             fill=NAVY)
    for i in range(4):
        px = x0 + 44 + i * 22
        canvas.line([px, y0 + 166, px, y0 + 178], fill=(120, 120, 120), width=3)
        canvas.line([px, y0 + 50, px, y0 + 62], fill=(120, 120, 120), width=3)
    canvas.text((x0 + 62, y0 + 96), "AI", font=bold(44), fill=(255, 255, 255))
    canvas.ellipse([x0 + 104, y0 + 128, x0 + 150, y0 + 174], outline=GOLD, width=6)
    canvas.line([x0 + 140, y0 + 164, x0 + 164, y0 + 188], fill=GOLD, width=6)


def court_art(canvas, x0, y0, x1, y1):
    """Courthouse pediment on columns, with a gavel resting below."""
    canvas.polygon([(x0 + 10, y0 + 46), (x0 + 150, y0 + 46), (x0 + 80, y0 + 6)],
                   fill=(128, 128, 128))
    canvas.ellipse([x0 + 72, y0 + 22, x0 + 88, y0 + 38], fill=GOLD)
    for cx in (x0 + 30, x0 + 80, x0 + 130):
        canvas.rectangle([cx - 8, y0 + 52, cx + 8, y0 + 138], fill=(255, 255, 255))
    canvas.rectangle([x0 + 8, y0 + 142, x0 + 152, y0 + 152], fill=(96, 104, 116))
    canvas.rounded_rectangle([x0 + 92, y0 + 156, x0 + 122, y0 + 172], radius=5,
                             fill=(122, 74, 30))
    canvas.line([x0 + 118, y0 + 164, x0 + 148, y0 + 188], fill=(122, 74, 30),
                width=6)


def quake_art(canvas, x0, y0, x1, y1):
    """Red seismograph trace above two shaking buildings and a crack."""
    trace = [(x0, y0 + 34), (x0 + 22, y0 + 34), (x0 + 30, y0 + 18),
             (x0 + 38, y0 + 50), (x0 + 46, y0 + 22), (x0 + 54, y0 + 44),
             (x0 + 62, y0 + 30), (x0 + 74, y0 + 62), (x0 + 82, y0 + 26),
             (x0 + 92, y0 + 46), (x0 + 104, y0 + 34), (x0 + 130, y0 + 34),
             (x0 + 138, y0 + 14), (x0 + 148, y0 + 52), (x0 + 160, y0 + 34)]
    canvas.line(trace, fill=(178, 34, 34), width=4, joint="curve")
    for bx, by, bw, bh in ((x0 + 14, y0 + 84, 52, 92),
                           (x0 + 92, y0 + 92, 48, 84)):
        canvas.rectangle([bx, by, bx + bw, by + bh], fill=(94, 68, 38))
        windows(canvas, bx, by, bw, bh, 2, 3)
    canvas.line([(x0, y0 + 184), (x0 + 40, y0 + 172), (x0 + 80, y0 + 184),
                 (x0 + 120, y0 + 170), (x0 + 160, y0 + 182)],
                fill=(40, 40, 40), width=4, joint="curve")


# ---- panels --------------------------------------------------------
def lead_panel(canvas):
    """Full-width lead story: Kyiv strikes, art left, text right."""
    x0, y0, x1, y1 = 24, 178, 1000, 456
    canvas.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=LEAD_BG)
    kyiv_art(canvas, 40, 190, 335, 448)
    tx = 358
    canvas.text((tx, 198), "EUROPE · WAR IN UKRAINE", font=bold(23),
                fill=RED_KICKER)
    lead_head = "KYIV HIT AGAIN AS STRIKES ENTER THIRD DAY"
    head_size, head_font = fit_size(lead_head, 57, 40, x1 - 24 - tx, 2)
    head_lines = wrap_text(lead_head, head_font, x1 - 24 - tx)
    deck_top = block(canvas, tx, 232, head_lines, head_font, NAVY,
                     head_size + 6) + 12
    block(canvas, tx, deck_top,
          wrap_text("Mall strike kills 4; at least 10 dead in the capital "
                    "on Thursday — Germany summons Moscow's envoy",
                    plain(27), x1 - 24 - tx),
          plain(27), MUTED, 34)


def mini_panel(canvas, box, bg, art_fn, kicker, kicker_colour,
               headline, deck):
    """One of the four smaller story panels: art left, text right."""
    x0, y0, x1, y1 = box
    canvas.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=bg)
    art_fn(canvas, x0 + 14, y0 + 22, x0 + 176, y1 - 22)
    tx = x0 + 188
    canvas.text((tx, y0 + 18), kicker, font=bold(19), fill=kicker_colour)
    head_size, head_font = fit_size(headline, 33, 24, x1 - 18 - tx, 3)
    head_lines = wrap_text(headline, head_font, x1 - 18 - tx)
    y = block(canvas, tx, y0 + 48, head_lines, head_font, INK, head_size + 5)
    deck_top = y + 8
    deck_size = 21
    while deck_size > 16:
        deck_font = plain(deck_size)
        deck_lines = wrap_text(deck, deck_font, x1 - 18 - tx)
        if deck_top + len(deck_lines) * (deck_size + 5) <= y1 - 10:
            break
        deck_size -= 1
    block(canvas, tx, deck_top, deck_lines, deck_font, MUTED, deck_size + 5)


# ---- the poster ----------------------------------------------------
def build_poster():
    sheet = Image.new("RGB", (CANVAS, CANVAS), PAPER)
    canvas = ImageDraw.Draw(sheet)

    # Masthead.
    canvas.rounded_rectangle([24, 22, 1000, 150], radius=16, fill=NAVY)
    canvas.text((512, 34), "WORLD NEWS", font=bold(88), fill=(255, 255, 255),
                anchor="ma")
    spaced_text(canvas, 512, 118, "FRIDAY 4 DECEMBER 2026", bold(27), GOLD)
    canvas.rectangle([24, 164, 1000, 168], fill=GOLD)

    lead_panel(canvas)

    mini_panel(canvas, (24, 472, 504, 712), PINK_BG, train_art,
               "ASIA", RED_KICKER,
               "KIM HEADS HOME AFTER CHINA VISIT",
               "First state visit by a N. Korean leader in 44 years; "
               "ties to a \"new higher stage\"")
    mini_panel(canvas, (520, 472, 1000, 712), LILAC_BG, chip_art,
               "TECH", (74, 52, 140),
               "NVIDIA CHIEF GRILLED OVER CHINA CHIPS",
               "Senate grills Jensen Huang for 3+ hours; he admits chips "
               "are smuggled to China")
    mini_panel(canvas, (24, 728, 504, 968), PALE_BG, court_art,
               "JUSTICE", (30, 90, 130),
               "RESSA FINISHES AT DUTERTE TRIAL",
               "Nobel laureate ends 3 days on the stand at The Hague; "
               "trial resumes Friday")
    mini_panel(canvas, (520, 728, 1000, 968), SAND_BG, quake_art,
               "NATURE", (146, 102, 20),
               "5.5 QUAKE SHAKES CENTRAL TURKEY",
               "Corum tremor felt in Ankara; no casualties reported")

    canvas.text((512, 982),
                "Sources: Reuters · KCNA · USA Today · Asia Today — "
                "as reported on 4 December 2026",
                font=plain(17), fill=GREY_TEXT, anchor="ma")
    return sheet


def main():
    poster = build_poster()
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            OUT_NAME)
    poster.save(out_path, format="PNG", optimize=True)
    size = os.path.getsize(out_path)
    print(f"{OUT_NAME}: {poster.size[0]}x{poster.size[1]}, {size} bytes")
    if size > MAX_BYTES:
        raise SystemExit(f"error: {OUT_NAME} is over the 1 MiB limit")
    print("poster rendered OK")


if __name__ == "__main__":
    main()
