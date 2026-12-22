#!/usr/bin/env python3
"""NOT ME. — a cat, a mug, and an airtight alibi.

One square picture drawn entirely with PIL shapes at 2x supersample:
an orange tabby sits bolt upright beside a freshly toppled coffee mug,
one paw still raised in a helpful little wave, halo slightly crooked,
eyes pointedly looking anywhere but at the spill — while a trail of
coffee pawprints leads straight from the puddle back to its own paw.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = 1024 * S
OUT = "/output/entry.png" if os.path.isdir("/output") else "entry.png"

INK = (58, 36, 28)         # warm dark outline
WALL_TOP = (38, 110, 116)
WALL_BOT = (84, 158, 152)
TABLE = (166, 106, 62)
TABLE_D = (128, 78, 42)
FUR = (242, 150, 62)
FUR_D = (205, 108, 38)
CREAM = (255, 236, 205)
PINK = (244, 141, 150)
COFFEE = (74, 40, 20)
COFFEE_L = (122, 72, 34)
MUG = (214, 64, 64)
MUG_D = (168, 42, 46)
GOLD = (255, 205, 66)

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size):
    try:
        return ImageFont.truetype(FONT_B, size)
    except OSError:
        return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def pawprint(d, cx, cy, r, angle, colour):
    """A little coffee paw: one pad + four toes, rotated by angle (deg)."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy, rx, ry):
        x, y = cx + dx * ca - dy * sa, cy + dx * sa + dy * ca
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=colour)

    place(0, r * 0.35, r * 0.95, r * 0.75)
    for dx, dy in ((-1.05, -0.55), (-0.38, -0.95), (0.38, -0.95), (1.05, -0.55)):
        place(dx * r, dy * r, r * 0.34, r * 0.46)


def draw():
    img = Image.new("RGB", (W, W), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---------- room: teal wall, warm table ----------
    horizon = 1420
    for y in range(horizon):
        d.line([(0, y), (W, y)], fill=lerp(WALL_TOP, WALL_BOT, y / horizon))
    d.rectangle([0, horizon, W, W], fill=TABLE)
    for i, y in enumerate(range(horizon + 90, W, 150)):       # table planks
        d.line([(0, y), (W, y)], fill=TABLE_D, width=7)
    d.line([(0, horizon), (W, horizon)], fill=INK, width=10)
    # soft window light from upper left
    d.polygon([(0, 0), (900, 0), (300, horizon), (0, horizon)],
              fill=(255, 244, 200, 36))

    # crooked picture frame (also not the cat's fault, obviously)
    frame = Image.new("RGBA", (560, 440), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle([6, 6, 554, 434], 18, fill=(96, 58, 34), outline=INK, width=10)
    fd.rectangle([46, 46, 514, 394], fill=(250, 240, 214))
    fd.ellipse([180, 150, 380, 290], fill=(90, 160, 200))     # fish body
    fd.polygon([(370, 220), (470, 140), (470, 300)], fill=(70, 135, 175))
    fd.ellipse([225, 195, 255, 225], fill=INK)
    fd.arc([250, 235, 320, 285], 20, 130, fill=INK, width=8)
    img.paste(frame.rotate(-7, expand=True, resample=Image.BICUBIC),
              (1420, 120), frame.rotate(-7, expand=True, resample=Image.BICUBIC))

    # sticky note, ignored
    note = Image.new("RGBA", (360, 340), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.rectangle([8, 8, 352, 332], fill=(255, 224, 92), outline=INK, width=8)
    nd.ellipse([152, 22, 208, 78], fill=MUG, outline=INK, width=6)
    for i, line in enumerate(["MUG IS", "NOT", "A TOY!"]):
        f = font(70)
        tw = nd.textlength(line, font=f)
        nd.text(((360 - tw) / 2, 92 + i * 78), line, font=f, fill=INK)
    img.paste(note.rotate(5, expand=True, resample=Image.BICUBIC),
              (18, 56), note.rotate(5, expand=True, resample=Image.BICUBIC))

    # table front edge, so coffee can drip off it
    d.rectangle([0, 1946, W, W], fill=TABLE_D)
    d.line([(0, 1946), (W, 1946)], fill=INK, width=9)

    # ---------- the spill: overlapping puddles, glossy, still spreading --
    for box in ([1020, 1580, 1980, 1960], [1150, 1520, 1850, 1880],
                [920, 1680, 1500, 1980], [1500, 1660, 2030, 1940]):
        d.ellipse(box, fill=COFFEE)
    d.ellipse([1280, 1650, 1700, 1810], fill=(96, 56, 28))      # glossy sheen
    d.ellipse([1380, 1690, 1560, 1755], fill=(140, 88, 46))
    # drips sliding over the front edge
    for x, ln in ((1280, 52), (1520, 70), (1760, 44)):
        d.rounded_rectangle([x, 1880, x + 54, 1946 + ln], 27, fill=COFFEE)
        d.ellipse([x - 4, 1946 + ln - 26, x + 58, 1946 + ln + 34], fill=COFFEE)
    for x, y, r in ((1060, 1560, 30), (1960, 1540, 24), (2010, 1680, 34),
                    (950, 1620, 20)):
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=COFFEE)

    # coffee pawprints: from the puddle, straight to the suspect
    pawprint(d, 1215, 1835, 44, -105, (150, 96, 52))   # print in the puddle

    # ---------- CAT ----------
    cx = 720
    # tail curled around the base (front sweep added after the body)
    d.arc([cx - 450, 1400, cx + 470, 1980], 295, 178, fill=INK, width=132)
    d.arc([cx - 450, 1400, cx + 470, 1980], 295, 178, fill=FUR, width=104)

    # sitting body: wide haunches, upright chest
    d.ellipse([cx - 400, 1080, cx + 400, 1900], fill=FUR, outline=INK, width=12)
    d.ellipse([cx - 235, 1180, cx + 235, 1860], fill=CREAM)   # chest bib
    for sx in (-1, 1):                                        # haunch stripes
        for i in range(3):
            y = 1400 + i * 130
            d.arc([cx + sx * 250 - 110, y, cx + sx * 250 + 110, y + 150],
                  200 if sx < 0 else -20, 340 if sx < 0 else 160,
                  fill=FUR_D, width=26)
    # hind paws peeking out at the base
    for sx in (-1, 1):
        d.ellipse([cx + sx * 300 - 130, 1800, cx + sx * 300 + 130, 1930],
                  fill=FUR, outline=INK, width=10)
        for t in (-55, 0, 55):
            d.line([(cx + sx * 300 + t, 1862), (cx + sx * 300 + t, 1912)],
                   fill=INK, width=8)

    # grounded front leg — paw planted primly, in a coffee print
    d.rounded_rectangle([cx - 215, 1330, cx - 75, 1880], 66,
                        fill=FUR, outline=INK, width=11)
    d.ellipse([cx - 240, 1810, cx - 50, 1935], fill=CREAM, outline=INK, width=10)
    for t in (-52, 0, 52):
        d.line([(cx - 145 + t, 1872), (cx - 145 + t, 1920)], fill=INK, width=8)
    pawprint(d, cx - 145, 1872, 40, 0, (74, 40, 20, 150))

    # raised front leg: caught mid-wave, pink pads on full display
    d.line([(cx + 205, 1300), (cx + 430, 1010)], fill=INK, width=168)
    d.line([(cx + 205, 1300), (cx + 430, 1010)], fill=FUR, width=140)
    px, py = cx + 462, 940
    d.ellipse([px - 118, py - 132, px + 118, py + 132], fill=CREAM,
              outline=INK, width=11)
    d.ellipse([px - 52, py + 6, px + 52, py + 92], fill=PINK)          # main pad
    for dx, dy in ((-82, -58), (-30, -92), (30, -92), (82, -58)):      # toe beans
        d.ellipse([px + dx - 30, py + dy - 38, px + dx + 30, py + dy + 38],
                  fill=PINK)
    d.ellipse([px - 16, py + 96, px + 20, py + 150], fill=COFFEE)      # coffee drip

    # head
    hx, hy, hr = cx, 790, 355
    for sx in (-1, 1):                                        # ears
        ex = hx + sx * 255
        d.polygon([(ex - 130, hy - 190), (ex + sx * 95, hy - 480),
                   (ex + 150, hy - 150)], fill=FUR, outline=INK, width=12)
        d.polygon([(ex - 62, hy - 215), (ex + sx * 62, hy - 395),
                   (ex + 82, hy - 185)], fill=PINK)
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=FUR, outline=INK, width=13)
    for i, dx in enumerate((-150, -52, 52, 150)):             # forehead stripes
        d.line([(hx + dx, hy - hr + 26), (hx + dx * 0.82, hy - hr + 150)],
               fill=FUR_D, width=34)
    for sx in (-1, 1):                                        # cheek stripes
        for i in range(2):
            y = hy + 60 + i * 85
            d.line([(hx + sx * (hr - 18), y), (hx + sx * (hr - 150), y + 26)],
                   fill=FUR_D, width=26)
    d.ellipse([hx - 215, hy + 92, hx + 215, hy + 330], fill=CREAM)   # muzzle

    # huge innocent eyes, gazing up-left — anywhere but the mug
    for sx in (-1, 1):
        ex, ey = hx + sx * 150, hy - 28
        d.ellipse([ex - 104, ey - 128, ex + 104, ey + 128], fill=(255, 255, 255),
                  outline=INK, width=11)
        ix, iy = ex - 34, ey - 44                             # pupils averted
        d.ellipse([ix - 56, iy - 74, ix + 56, iy + 74], fill=(64, 150, 84))
        d.ellipse([ix - 25, iy - 58, ix + 25, iy + 58], fill=INK)
        d.ellipse([ix - 34, iy - 66, ix + 2, iy - 30], fill=(255, 255, 255))
        d.ellipse([ix + 14, iy + 22, ix + 40, iy + 48], fill=(255, 255, 255))
        # raised, pleading brows
        d.arc([ex - 112, ey - 238, ex + 112, ey - 108], 195, 345,
              fill=INK, width=20)
    # blush of pure innocence
    for sx in (-1, 1):
        d.ellipse([hx + sx * 262 - 62, hy + 96, hx + sx * 262 + 62, hy + 168],
                  fill=(244, 141, 150, 130))
    # nose + tiny "who, me?" mouth
    d.polygon([(hx - 44, hy + 128), (hx + 44, hy + 128), (hx, hy + 182)],
              fill=PINK, outline=INK, width=8)
    d.arc([hx - 78, hy + 168, hx + 2, hy + 248], 15, 165, fill=INK, width=13)
    d.arc([hx - 2, hy + 168, hx + 78, hy + 248], 15, 165, fill=INK, width=13)
    for sx in (-1, 1):                                        # whiskers
        reach = 430 if sx < 0 else 330                        # spare the paw
        for i, dy in enumerate((-8, 42, 92)):
            d.line([(hx + sx * 150, hy + 168 + dy),
                    (hx + sx * reach, hy + 120 + dy * 1.7)],
                   fill=(255, 255, 255), width=11)

    # stripes on the tail curled around the base
    for ang in (62, 90, 118):
        a = math.radians(ang)
        x, y = cx + 10 + 460 * math.cos(a), 1690 + 290 * math.sin(a)
        d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=FUR_D)

    # crooked halo, hovering at a guilty angle
    halo = Image.new("RGBA", (560, 200), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([26, 46, 534, 164], outline=GOLD, width=42)
    hd.ellipse([26, 46, 534, 164], outline=(255, 238, 170), width=14)
    halo = halo.rotate(11, expand=True, resample=Image.BICUBIC)
    img.paste(halo, (hx - 300, hy - hr - 265), halo)
    d = ImageDraw.Draw(img, "RGBA")

    # escaping pawprints along the table's front edge, toward the suspect
    for px_, py_, ang in ((1180, 2002, -100), (1010, 2018, -88),
                          (845, 2002, -104)):
        pawprint(d, px_, py_, 36, ang, COFFEE)

    # ---------- the mug, freshly toppled on its side ----------
    # handle first, arcing off the top of the fallen body
    d.arc([1580, 1150, 1920, 1490], 180, 360, fill=INK, width=86)
    d.arc([1580, 1150, 1920, 1490], 180, 360, fill=MUG, width=58)
    # body lying horizontal, mouth facing the cat
    d.rounded_rectangle([1420, 1330, 1930, 1740], 95, fill=MUG,
                        outline=INK, width=13)
    d.rectangle([1846, 1342, 1918, 1728], fill=MUG_D)             # base band
    d.rounded_rectangle([1548, 1418, 1852, 1652], 34, fill=(255, 244, 226))
    f1 = font(70)
    for line, y in (("#1 BEST", 1446), ("HUMAN", 1530)):
        tw = d.textlength(line, font=f1)
        d.text((1700 - tw / 2, y), line, font=f1, fill=MUG_D)
    d.line([(1560, 1405), (1648, 1492), (1612, 1562), (1708, 1665)],
           fill=INK, width=10)                                    # crack of doom
    # open mouth: tall ellipse, coffee still inside the rim
    d.ellipse([1330, 1322, 1520, 1748], fill=(255, 244, 226),
              outline=INK, width=13)
    d.ellipse([1368, 1362, 1492, 1708], fill=COFFEE)
    d.ellipse([1392, 1410, 1452, 1560], fill=COFFEE_L)
    # coffee glugging out of the mouth into the puddle
    d.polygon([(1360, 1640), (1460, 1660), (1490, 1840), (1310, 1840)],
              fill=COFFEE)
    d.ellipse([1285, 1800, 1510, 1885], fill=COFFEE_L)
    d.ellipse([1330, 1822, 1430, 1862], fill=(176, 116, 64))
    # steam curls of fresh evidence
    for x in (1410, 1580):
        d.arc([x - 48, 1060, x + 48, 1210], 270, 110,
              fill=(255, 255, 255, 150), width=15)
        d.arc([x - 48, 1190, x + 48, 1340], 90, 290,
              fill=(255, 255, 255, 190), width=17)

    return img.resize((1024, 1024), Image.LANCZOS)


if __name__ == "__main__":
    pic = draw()
    pic.save(OUT, optimize=True)
    print("wrote", OUT, pic.size, os.path.getsize(OUT), "bytes")
