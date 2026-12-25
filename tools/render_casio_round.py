#!/usr/bin/env python3
"""Casio style, ROUND face. No branding, no square panel.
Full-circle pale LCD, seven-segment digits with ghost segments,
segmented battery ring around the edge, same stack as the real build:
time, zones, divider, temperature / steps, date.
Data: 07:11, THU 25 DEC, 8C, 8,225 steps, zones 23:11 / 00:41 / 03:11 / 06:11.
"""
from PIL import Image, ImageDraw, ImageFont
import math

S = 3
W = 416 * S
NOTO = "/usr/share/fonts/truetype/noto"
mono_b = lambda px: ImageFont.truetype(f"{NOTO}/NotoSansMono-Bold.ttf", px * S)
cond_b = lambda px: ImageFont.truetype(f"{NOTO}/NotoSans-CondensedBold.ttf", px * S)
cond_m = lambda px: ImageFont.truetype(f"{NOTO}/NotoSans-CondensedMedium.ttf", px * S)

LCD = (201, 210, 192)
INK = (26, 30, 26)
GHOST = (188, 198, 180)
GHOST_RING = (168, 178, 160)
BLUE = (0, 84, 164)

img = Image.new("RGB", (W, W), (32, 32, 34))
d = ImageDraw.Draw(img)
cx = cy = W // 2

# full round LCD with a thin black rim, no text on the rim
d.ellipse([2, 2, W - 2, W - 2], fill=(14, 14, 16))
d.ellipse([9 * S, 9 * S, W - 9 * S, W - 9 * S], fill=LCD)

# segmented battery ring: 40 blocks, 51 percent filled
segs = 40
filled = round(segs * 0.51)
r = 193 * S
for i in range(segs):
    a0 = -90 + i * (360.0 / segs) + 1.2
    a1 = -90 + (i + 1) * (360.0 / segs) - 1.2
    col = INK if i < filled else GHOST_RING
    d.arc([cx - r, cy - r, cx + r, cy + r], start=a0, end=a1, fill=col, width=7 * S)

SEG = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd",
    " ": "", "-": "g",
}

def draw_digit(draw, x, y, w, h, ch, colour):
    t = max(2, int(w * 0.18))
    segs_poly = {
        "a": [(t // 2, 0), (w - t // 2, 0), (w - t, t), (t, t)],
        "g": [(t // 2, h // 2 - t // 2), (t, h // 2), (w - t, h // 2), (w - t // 2, h // 2 - t // 2),
              (w - t // 2, h // 2 + t // 2), (w - t, h // 2 + t // 2), (t, h // 2 + t // 2), (t // 2, h // 2 + t // 2)],
        "d": [(t // 2, h), (t, h - t), (w - t, h - t), (w - t // 2, h)],
        "f": [(0, t // 2), (t, t), (t, h // 2 - 1), (0, h // 2 - t // 2)],
        "b": [(w, t // 2), (w, h // 2 - t // 2), (w - t, h // 2 - 1), (w - t, t)],
        "e": [(0, h // 2 + t // 2), (t, h // 2 + 1), (t, h - t), (0, h - t // 2)],
        "c": [(w, h // 2 + t // 2), (w, h - t // 2), (w - t, h - t), (w - t, h // 2 + 1)],
    }
    for name in SEG.get(ch, ""):
        pts = segs_poly[name]
        draw.polygon([(x + px, y + py) for px, py in pts], fill=colour)

def seg_positions(text, dw, spacing):
    pos, cur = [], 0
    for ch in text:
        pos.append((cur, ch))
        if ch == ":":
            cur += int(dw * 0.45) + spacing // 2
        elif ch in ",.":
            cur += int(dw * 0.35) + spacing // 2
        else:
            cur += dw + spacing
    return pos, cur - spacing

def draw_seg_number(x, y, text, dw, dh, colour=INK, spacing=None):
    if spacing is None:
        spacing = int(dw * 0.28)
    pos, total = seg_positions(text, dw, spacing)
    d2 = ImageDraw.Draw(img)
    for px, ch in pos:
        if ch not in ":,.":
            draw_digit(d2, x + px, y, dw, dh, "8", GHOST)
    for px, ch in pos:
        if ch == ":":
            r = max(2 * S, int(dw * 0.11))
            for fy in (0.30, 0.70):
                d2.ellipse([x + px, y + dh * fy - r, x + px + 2 * r, y + dh * fy + r], fill=colour)
        elif ch in ",.":
            r = max(2 * S, int(dw * 0.10))
            d2.polygon([(x + px, y + dh - 2 * r), (x + px + 2 * r, y + dh - 2 * r), (x + px + r, y + dh + r)], fill=colour)
        else:
            draw_digit(d2, x + px, y, dw, dh, ch, colour)
    return total

def seg_width(text, dw, spacing=None):
    if spacing is None:
        spacing = int(dw * 0.28)
    return seg_positions(text, dw, spacing)[1]

# stack heights (416 units): time, labels, zones, divider, values, date
time_dw, time_dh = 46, 92
label_h, zone_dw, zone_dh = 32, 12, 28
value_dw, value_dh = 22, 42
date_f = mono_b(27)
db = d.textbbox((0, 0), "THU 25 DEC", font=date_f)
date_h = (db[3] - db[1]) // S
total = time_dh + 4 + label_h + 2 + zone_dh + 10 + 8 + value_dh + 8 + date_h
y = (416 - total) // 2

# sun arc behind the time, ink-grey, evening marker near the right end
time_centre = y + time_dh // 2
arc_r, arc_cy = 138 * S, (time_centre + 80) * S
for i in range(36):
    t = i / 36.0
    a1, a2 = 180 - t * 180, 180 - (i + 1) / 36.0 * 180
    d.arc([cx - arc_r, arc_cy - arc_r, cx + arc_r, arc_cy + arc_r], start=a2, end=a1, fill=(150, 160, 148), width=3 * S)

# main time
tw = seg_width("07:11", time_dw * S)
draw_seg_number(cx - tw // 2, y * S, "07:11", time_dw * S, time_dh * S)
y += time_dh + 4

# zones
labels = ["DXB", "DEL", "SIN", "MEL"]
zones = ["23:11", "00:41", "03:11", "06:11"]
zw = seg_width("00:00", zone_dw * S, spacing=int(zone_dw * S * 0.22))
lw = max(d.textlength(l, font=cond_b(28)) for l in labels)
col_w = max(zw, lw) + 16 * S
block_w = col_w * 4
col0 = cx - block_w / 2 + col_w / 2
label_centre = (y + label_h / 2) * S
for i, lab in enumerate(labels):
    d.text((col0 + i * col_w, label_centre), lab, font=cond_b(28), fill=BLUE, anchor="mm")
y += label_h + 2
zone_y = y * S
for i, z in enumerate(zones):
    x = col0 + i * col_w
    draw_seg_number(int(x - zw / 2), zone_y, z, zone_dw * S, zone_dh * S, spacing=int(zone_dw * S * 0.22))
    if i < 3:
        d.line([x + col_w / 2, label_centre - (label_h // 2) * S, x + col_w / 2, zone_y + zone_dh * S], fill=(140, 150, 138), width=1 * S)
y += zone_dh + 10

# divider
d.line([cx - block_w / 2, y * S, cx + block_w / 2, y * S], fill=INK, width=2 * S)
divider_y = y
y += 8

# values: temperature left, steps right, segmented
temp_w = seg_width("8", value_dw * S, spacing=int(value_dw * S * 0.22))
steps_w = seg_width("8,225", value_dw * S, spacing=int(value_dw * S * 0.22))
half_w = max(temp_w, steps_w)
wx = cx - half_w / 2 - 12 * S
sx = cx + half_w / 2 + 12 * S
draw_seg_number(int(wx - temp_w / 2), y * S, "8", value_dw * S, value_dh * S, spacing=int(value_dw * S * 0.22))
d.text((wx + temp_w / 2 + 6 * S, (y + value_dh / 2) * S), "\u00b0C", font=mono_b(24), fill=INK, anchor="lm")
draw_seg_number(int(sx - steps_w / 2), y * S, "8,225", value_dw * S, value_dh * S, spacing=int(value_dw * S * 0.22))
d.line([cx, (divider_y + 4) * S, cx, (y + value_dh) * S], fill=(140, 150, 138), width=1 * S)
y += value_dh + 8

# date, mono caps, same visual weight as the values
d.text((cx, (y + date_h / 2) * S), "THU 25 DEC", font=date_f, fill=INK, anchor="mm")

img = img.resize((832, 832), Image.LANCZOS)
out = "/home/hatch/workspace/garmin-athlete-os-watchface/casio-round-preview.png"
img.save(out)
print(out)
