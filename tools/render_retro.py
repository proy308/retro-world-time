#!/usr/bin/env python3
"""Retro-look render of the current Athlete OS face.
Same layout, same TTFs and sizes as the real build (scaled x2 for display),
only the styling changes: 1970s LED palette, bezel minute ticks, warm rings.
Data: 07:11, THU 25 DEC, 8C, 8,225 steps, zones from 19:11 London.
"""
from PIL import Image, ImageDraw, ImageFont
import math

S = 2
W = 416 * S
NOTO = "/usr/share/fonts/truetype/noto"
time_f = ImageFont.truetype(f"{NOTO}/NotoSans-CondensedBlack.ttf", 108 * S)
label_f = ImageFont.truetype(f"{NOTO}/NotoSans-CondensedBold.ttf", 37 * S)
zone_f = ImageFont.truetype(f"{NOTO}/NotoSans-CondensedMedium.ttf", 31 * S)
value_f = ImageFont.truetype(f"{NOTO}/NotoSans-CondensedBold.ttf", 38 * S)

BG = (16, 10, 6)
AMBER = (255, 176, 0)
AMBER_DIM = (204, 102, 0)
CREAM = (245, 230, 200)
CREAM_DIM = (176, 158, 128)
RING_OFF = (58, 36, 18)
TEAL = (94, 196, 182)

img = Image.new("RGB", (W, W), (30, 30, 30))
d = ImageDraw.Draw(img)
cx = cy = W // 2

# face disc
d.ellipse([4, 4, W - 4, W - 4], fill=BG)

# bezel minute ticks (retro styling addition)
for i in range(60):
    a = math.radians(i * 6 - 90)
    long_tick = (i % 5 == 0)
    r1 = 196 * S
    r0 = (184 if long_tick else 190) * S
    col = CREAM if long_tick else CREAM_DIM
    wdt = 3 * S if long_tick else 1 * S
    d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a),
            cx + r1 * math.cos(a), cy + r1 * math.sin(a)], fill=col, width=wdt)

# battery ring just inside ticks, 51 percent, amber to orange
r = 178 * S
d.arc([cx - r, cy - r, cx + r, cy + r], start=0, end=360, fill=RING_OFF, width=4 * S)
d.arc([cx - r, cy - r, cx + r, cy + r], start=-90, end=-90 + 0.51 * 360, fill=AMBER_DIM, width=4 * S)

def centred(y_centre, text, font, fill):
    d.text((cx, y_centre), text, font=font, fill=fill, anchor="mm")

def text_h(font, text="00:00"):
    b = d.textbbox((0, 0), text, font=font)
    return b[3] - b[1]

# measured stack, same order as the watch code
time_str = "07:11"
labels = ["DXB", "DEL", "SIN", "MEL"]
zones = ["23:11", "00:41", "03:11", "06:11"]
temp_str, steps_str = "8\u00b0C", "8,225"
date_str = "THU 25 DEC"

th = text_h(time_f, time_str)
lh = text_h(label_f, "DXB")
zh = text_h(zone_f, "00:00")
vh = text_h(value_f, steps_str)
dh = text_h(value_f, date_str)
total = th + 2*S + lh + 2*S + zh + 8*S + 6*S + vh + 6*S + dh
y = (W - total) // 2

# sun arc behind the time: dim evening gradient arc (night, no sun dot)
time_centre = y + th // 2
arc_r = 140 * S
arc_cy = time_centre + 84 * S
for i in range(36):
    t = i / 36.0
    col = (int(70 + 20 * t), int(38 + 10 * t), int(60 - 30 * t))
    a1 = 180 - t * 180
    a2 = 180 - (i + 1) / 36.0 * 180
    d.arc([cx - arc_r, arc_cy - arc_r, cx + arc_r, arc_cy + arc_r],
          start=a2, end=a1, fill=col, width=3 * S)

# soft amber glow behind time, then time
glow = Image.new("RGB", (W, W), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.text((cx, time_centre), time_str, font=time_f, fill=(60, 30, 0), anchor="mm")
from PIL import ImageFilter
img.paste(Image.blend(img, glow, 0.35), (0, 0))
d = ImageDraw.Draw(img)
centred(time_centre, time_str, time_f, AMBER)
y += th + 2 * S

# zones
col_w = max(d.textlength(z, font=zone_f) for z in zones)
col_w = max(col_w, max(d.textlength(l, font=label_f) for l in labels)) + 16 * S
block_w = col_w * 4
col0 = cx - block_w / 2 + col_w / 2
label_centre = y + lh // 2
for i, lab in enumerate(labels):
    d.text((col0 + i * col_w, label_centre), lab, font=label_f, fill=CREAM_DIM, anchor="mm")
y += lh + 2 * S
zone_centre = y + zh // 2
for i, z in enumerate(zones):
    x = col0 + i * col_w
    d.text((x, zone_centre), z, font=zone_f, fill=CREAM, anchor="mm")
    if i < 3:
        d.line([x + col_w / 2, label_centre - lh / 2, x + col_w / 2, zone_centre + zh / 2],
               fill=(90, 70, 44), width=1 * S)
y += zh + 8 * S

# divider
d.line([cx - block_w / 2, y, cx + block_w / 2, y], fill=(120, 92, 52), width=1 * S)
divider_y = y
y += 6 * S

# values
half_w = max(d.textlength(temp_str, font=value_f), d.textlength(steps_str, font=value_f))
wx = cx - half_w / 2 - 12 * S
sx = cx + half_w / 2 + 12 * S
value_centre = y + vh // 2
d.text((wx, value_centre), temp_str, font=value_f, fill=TEAL, anchor="mm")
d.text((sx, value_centre), steps_str, font=value_f, fill=CREAM, anchor="mm")
d.line([cx, divider_y + 6 * S, cx, value_centre + vh / 2], fill=(120, 92, 52), width=1 * S)
y += vh + 6 * S

# date
centred(y + dh // 2, date_str, value_f, AMBER)

img = img.resize((832, 832), Image.LANCZOS)
out = "/home/hatch/workspace/garmin-athlete-os-watchface/retro-preview.png"
img.save(out)
print(out)
