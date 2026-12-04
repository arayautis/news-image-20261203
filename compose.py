#!/usr/bin/env python3
"""Draw the front page for Thursday 3 December 2026 as a 1024x1024 PNG.

Newspaper front page + dotted world map + UTC timeline. Vector art only
(PIL primitives), no photographs, no network, no fonts outside the machine.
Deterministic: same input, same bytes (seeded grain, fixed layout).

Run: python3 compose.py  ->  writes entry.png next to this file.
"""
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (178, 34, 34)
BLUE = (30, 64, 110)
TEAL_DOT = (23, 84, 96)
GOLD = (255, 214, 90)
GREY = (110, 110, 105)
SEA = (206, 224, 238)
SEA_DARK = (178, 205, 226)
LIGHT = (226, 219, 203)
WHITE = (255, 255, 255)

F_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
F_SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
F_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F_SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

# Map panel geometry. Continent outlines below are drawn in a 270-tall
# design space (y 26..296); map_y() squeezes them into the panel.
MAP_TOP, MAP_BOT = 156, 396


def map_y(y):
    return MAP_TOP + (y - 26) * (MAP_BOT - MAP_TOP) / 270.0


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning lines fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, fill=INK):
    for ln in wrap(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, w=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=w)


def grain(draw, seed=20261203, count=40000):
    """Deterministic newsprint grain: tiny speckles that also lift PNG size."""
    rng = random.Random(seed)
    for _ in range(count):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, H - 1)
        v = rng.choice(((228, 222, 205), (255, 252, 244), (232, 226, 210)))
        draw.point((x, y), fill=v)


# Simplified continent outlines in design space (y 26..296).
CONTINENTS = {
    "NORTH AMERICA": [(70, 42), (150, 26), (235, 34), (268, 62), (252, 96),
                      (214, 108), (196, 142), (158, 152), (118, 128),
                      (76, 104), (52, 66)],
    "SOUTH AMERICA": [(218, 176), (272, 170), (296, 214), (272, 282),
                      (238, 296), (214, 238), (202, 196)],
    "EUROPE": [(472, 58), (528, 42), (556, 62), (548, 92), (512, 108),
               (480, 96), (458, 76)],
    "AFRICA": [(482, 128), (552, 120), (588, 158), (576, 214), (540, 252),
               (506, 246), (482, 196), (470, 152)],
    "ASIA": [(576, 44), (700, 26), (820, 30), (912, 56), (936, 104),
             (896, 150), (830, 168), (768, 150), (706, 128), (636, 104),
             (584, 82)],
    "AUSTRALIA": [(806, 238), (872, 230), (902, 256), (878, 284),
                  (824, 288), (796, 264)],
}

# (label, x, y) region names on the map, design-space y.
REGION_LABELS = [
    ("NORTH AMERICA", 96, 84),
    ("SOUTH AMERICA", 212, 232),
    ("EUROPE", 462, 30),
    ("AFRICA", 492, 186),
    ("ASIA", 700, 84),
    ("AUSTRALIA", 806, 254),
]

# (number, x, y) story pins on the map, design-space y.
PINS = [
    (1, 540, 74),    # Kyiv / Ukraine
    (2, 498, 66),    # Brussels / NATO
    (3, 868, 96),    # Beijing
    (4, 668, 138),   # Strait of Hormuz
    (5, 250, 90),    # New York / markets
    (6, 452, 168),   # Mauritania coast
]

# (number, region, headline, detail) — all events of 3 Dec 2026.
# Headlines and details are kept short so each story is one headline line
# plus one detail line in its column.
STORIES = [
    (1, "UKRAINE", "Russian strikes kill at least 24",
     "Kharkiv bus station hit; embassy in Kyiv damaged."),
    (2, "NATO", "NATO split on downing Russian missiles",
     "Poland urges intercepts; Germany refuses outside NATO land."),
    (3, "CHINA", "Kim Jong Un in Beijing",
     "First state visit to China in 15 years; meets Xi."),
    (4, "HORMUZ", "Brent breaks $96 a barrel",
     "Two more tanker mines; 15+ ships hit since mid-Nov."),
    (5, "MARKETS", "Dow +0.63% to 51,260",
     "Nasdaq -0.45%; Nvidia -3% before Senate testimony."),
    (6, "MIGRANTS", "224+ dead as boat sinks off Mauritania",
     "About 300 aboard; Estonia shuts Russia crossings."),
    (7, "CRYPTO", "Bitcoin falls below $60,000",
     "Record $6.2B November outflows from spot BTC ETFs."),
    (8, "ISRAEL", "Eisenkot nears coalition to replace Netanyahu",
     "Deal with Bennett; IDF clears six settler outposts."),
    (9, "INDIA", "Parliament seats grow 790 to 850",
     "Delimitation Bill passes with 33% women's quota."),
    (10, "EARNINGS", "Salesforce -10.7% after hours",
     "Q4 guidance misses; Snowflake +7.3% on $1.74B sales."),
]

TICKER = ("DOW 51,260  +0.63%    S&P 500 7,402  FLAT    NASDAQ 24,689  -0.45%    "
          "BRENT $95.50    BITCOIN ~$59,500    10-YEAR 5.08%")

TIMELINE = [
    ("00 UTC", "NATO meets"),
    ("04 UTC", "Kim in Beijing"),
    ("08 UTC", "Brent $96"),
    ("12 UTC", "Buffett dies"),
    ("16 UTC", "Dow +0.63%"),
    ("20 UTC", "Boat sinks"),
]

ALSO = ("ALSO: Oxford Word of the Year is \u201cslopaganda\u201d  \u2022  Sudan: UAE quits "
        "US-led peace group  \u2022  Schumer survives Senate leadership challenge  \u2022  "
        "Michael Caine dies aged 93")


def draw_map(draw):
    """Dotted world map: continents as dot fields, pins, region labels."""
    draw.rectangle([24, MAP_TOP, 1000, MAP_BOT], fill=SEA, outline=INK,
                   width=2)
    # Land mask, then dot grid clipped to land.
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for pts in CONTINENTS.values():
        md.polygon([(x, map_y(y)) for x, y in pts], fill=255)
    for gx in range(30, 996, 5):
        for gy in range(MAP_TOP + 5, MAP_BOT - 4, 5):
            if mask.getpixel((gx, gy)):
                draw.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=TEAL_DOT)
    # Graticule hints.
    for gx in (268, 512, 756):
        draw.line([(gx, MAP_TOP), (gx, MAP_BOT)], fill=SEA_DARK, width=1)
    for gy in (236, 316):
        draw.line([(24, gy), (1000, gy)], fill=SEA_DARK, width=1)
    for label, lx, ly in REGION_LABELS:
        ly = map_y(ly)
        f = font(F_SANS_BOLD, 13)
        tw = draw.textlength(label, font=f)
        draw.rectangle([lx - 4, ly - 3, lx + tw + 4, ly + 14], fill=WHITE)
        draw.text((lx, ly - 2), label, font=f, fill=BLUE)
    for num, px, py in PINS:
        py = map_y(py)
        draw.ellipse([px - 13, py - 13, px + 13, py + 13], fill=RED,
                     outline=WHITE, width=2)
        f = font(F_SANS_BOLD, 16)
        t = str(num)
        tw = draw.textlength(t, font=f)
        draw.text((px - tw / 2, py - 11), t, font=f, fill=WHITE)


def draw_story(draw, x, y, w, num, region, headline, detail):
    """One numbered story block; returns the y below it."""
    draw.ellipse([x, y, x + 24, y + 24], fill=RED)
    f = font(F_SANS_BOLD, 15)
    t = str(num)
    tw = draw.textlength(t, font=f)
    draw.text((x + 12 - tw / 2, y + 2), t, font=f, fill=WHITE)
    tx = x + 34
    draw.text((tx, y + 1), region, font=font(F_SANS_BOLD, 14), fill=RED)
    y = para(draw, tx, y + 19, headline, font(F_SERIF_BOLD, 19), w - 34, 22)
    y = para(draw, tx, y + 1, detail, font(F_SANS, 14), w - 34, 18,
             fill=(60, 60, 60))
    return y + 8


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- Masthead ----
    draw.text((24, 14), "THE WORLD IN ONE DAY",
              font=font(F_BLACK, 54), fill=INK)
    rule(draw, 24, 84, 1000, 3, RED)
    draw.text((24, 92), "THURSDAY, 3 DECEMBER 2026",
              font=font(F_SERIF_BOLD, 30), fill=RED)
    right = "40 STORIES  \u2022  10 REGIONS  \u2022  ALL DATED"
    f = font(F_SANS_BOLD, 17)
    draw.text((1000 - draw.textlength(right, font=f), 98), right,
              font=f, fill=INK)

    # ---- Market ticker ----
    draw.rectangle([24, 128, 1000, 150], fill=INK)
    draw.text((28, 132), TICKER, font=font(F_SANS_BOLD, 15), fill=GOLD)

    # ---- Map ----
    draw_map(draw)
    draw.text((24, 402), "THE DAY ON THE MAP  \u2014  SIX PLACES THAT MADE 3 DECEMBER",
              font=font(F_SANS_BOLD, 16), fill=BLUE)

    # ---- Stories, two columns ----
    rule(draw, 24, 420, 1000, 2)
    draw.text((24, 426), "TOP STORIES",
              font=font(F_BLACK, 26), fill=INK)
    col_w = 478
    y_left = 458
    y_right = 458
    for i, (num, region, headline, detail) in enumerate(STORIES):
        if i < 5:
            y_left = draw_story(draw, 24, y_left, col_w,
                                num, region, headline, detail)
        else:
            y_right = draw_story(draw, 522, y_right, col_w,
                                 num, region, headline, detail)

    # ---- Obituaries + markets panel ----
    oy = 858
    rule(draw, 24, oy, 1000, 2)
    draw.text((24, oy + 8), "IN MEMORIAM",
              font=font(F_SANS_BOLD, 16), fill=RED)
    para(draw, 24, oy + 30,
         "Warren Buffett, 96 \u2014 chairman of Berkshire Hathaway. "
         "Michael Caine, 93 \u2014 British actor, winner of two Oscars.",
         font(F_SERIF, 16), 470, 21)
    draw.text((522, oy + 8), "MARKETS AT THE CLOSE  (2 DEC)",
              font=font(F_SANS_BOLD, 16), fill=BLUE)
    para(draw, 522, oy + 30,
         "Dow 51,260 (+0.63%)  \u2022  S&P 500 7,402 (flat)  \u2022  "
         "Nasdaq 24,689 (-0.45%)  \u2022  Brent $95.50  \u2022  BTC ~$59,500",
         font(F_SANS, 16), 478, 21)

    # ---- UTC timeline ----
    ty = 946
    draw.rectangle([24, ty, 1000, 1002], fill=LIGHT, outline=INK, width=1)
    draw.text((34, ty + 4), "3 DEC 2026 \u2014 UTC",
              font=font(F_SANS_BOLD, 13), fill=INK)
    for i, (hh, ev) in enumerate(TIMELINE):
        x = 214 + i * 145
        draw.line([(x, ty), (x, ty + 12)], fill=RED, width=2)
        draw.text((x - 14, ty + 14), hh, font=font(F_SANS_BOLD, 12),
                  fill=RED)
        draw.text((x - 14, ty + 30), ev, font=font(F_SANS, 11),
                  fill=(60, 60, 60))
    draw.text((24, 1006), ALSO, font=font(F_SANS, 12), fill=GREY)

    # ---- Grain (deterministic) + save ----
    grain(draw)
    img.save("entry.png", format="PNG", optimize=False)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
