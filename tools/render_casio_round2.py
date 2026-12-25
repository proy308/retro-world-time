#!/usr/bin/env python3
"""Casio F-91W style render of the Athlete OS face.
Round black resin bezel, pale LCD panel, seven-segment digits drawn as
polygons with ghost segments behind, printed blue/red bezel labels.
Same data as the retro render: 07:11, THU 25 DEC, 8C, 8,225 steps,
zones 23:11 / 00:41 / 03:11 / 06:11, battery about half.
"""
from PIL import Image, ImageDraw, ImageFont

S = 3
W = 416 * S
NOTO = "/usr/share/fonts/truetype/noto"
mono_b = lambda px: ImageFont.truetype(f"{NOTO}/NotoSansMono-Bold.ttf", px * S)
cond_b = lambda px: ImageFont.truetype(f"{NOTO}/NotoSans-CondensedBold.ttf", px * S)
cond_m = lambda px: ImageFont.truetype(f"{NOTO}/NotoSans-CondensedMedium.ttf", px * S)

LCD = (201, 210, 192)
LCD_SHADE = (182, 192, 172)
INK = (26, 30, 26)
GHOST = (26, 30, 26, 28)
BLUE = (0, 84, 164)
RED = (210, 38, 48)
BEZEL = (18, 18, 20)
BEZEL_TXT = (225, 228, 230)

img = Image.new("RGB", (W, W), (40, 40, 42))
d = ImageDraw.Draw(img, "RGBA")
cx = cy = W // 2

# round resin bezel, no branding text
d.ellipse([2, 2, W - 2, W - 2], fill=BEZEL)

# bezel printed labels

# LCD panel: same internal placement as the square version
# (px0..py1 still define the layout box), but the panel itself is round.
px0, py0, px1, py1 = 62 * S, 62 * S, W - 62 * S, W - 62 * S
lcd_r0, lcd_r1 = 14 * S, W - 14 * S
d.ellipse([lcd_r0 - 4 * S, lcd_r0 - 4 * S, lcd_r1 + 4 * S, lcd_r1 + 4 * S], fill=(90, 96, 88))
d.ellipse([lcd_r0, lcd_r0, lcd_r1, lcd_r1], fill=LCD)
# LCD shading: lighter top band, clipped to the circle
band = Image.new("RGB", (W, W), LCD)
bd = ImageDraw.Draw(band)
bd.rectangle([0, 0, W, 118 * S], fill=(208, 216, 200))
mask = Image.new("L", (W, W), 0)
md = ImageDraw.Draw(mask)
md.ellipse([lcd_r0, lcd_r0, lcd_r1, lcd_r1], fill=255)
img.paste(band, (0, 0), mask)
d = ImageDraw.Draw(img, "RGBA")

SEG = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd",
    " ": "", "-": "g",
}

def draw_digit(draw, x, y, w, h, ch, colour, ghost=False):
    t = max(2, int(w * 0.18))
    hw, hh = w, h
    segs = {
        "a": [(t // 2, 0), (hw - t // 2, 0), (hw - t, t), (t, t)],
        "g": [(t // 2, hh // 2 - t // 2), (t, hh // 2), (hw - t, hh // 2), (hw - t // 2, hh // 2 - t // 2),
              (hw - t // 2, hh // 2 + t // 2), (hw - t, hh // 2 + t // 2), (t, hh // 2 + t // 2), (t // 2, hh // 2 + t // 2)],
        "d": [(t // 2, hh), (t, hh - t), (hw - t, hh - t), (hw - t // 2, hh)],
        "f": [(0, t // 2), (t, t), (t, hh // 2 - 1), (0, hh // 2 - t // 2)],
        "b": [(hw, t // 2), (hw, hh // 2 - t // 2), (hw - t, hh // 2 - 1), (hw - t, t)],
        "e": [(0, hh // 2 + t // 2), (t, hh // 2 + 1), (t, hh - t), (0, hh - t // 2)],
        "c": [(hw, hh // 2 + t // 2), (hw, hh - t // 2), (hw - t, hh - t), (hw - t, hh // 2 + 1)],
    }
    on = SEG.get(ch, "")
    for name, pts in segs.items():
        if ghost or name in on:
            c = GHOST if ghost else colour
            draw.polygon([(x + px, y + py) for px, py in pts], fill=c)

def draw_seg_number(x, y, text, dw, dh, colour=INK, spacing=None, ghost=True):
    if spacing is None:
        spacing = int(dw * 0.28)
    cur = x
    overlay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    positions = []
    for ch in text:
        if ch == ":":
            positions.append((cur, ":"))
            cur += int(dw * 0.45) + spacing // 2
        elif ch == ",":
            positions.append((cur, ","))
            cur += int(dw * 0.35) + spacing // 2
        elif ch == ".":
            positions.append((cur, "."))
            cur += int(dw * 0.35) + spacing // 2
        else:
            positions.append((cur, ch))
            cur += dw + spacing
    total = cur - spacing - x
    d2 = ImageDraw.Draw(img, "RGBA")
    if ghost:
        ghost_col = (188, 198, 180)
        for px, ch in positions:
            if ch not in ":,.":
                for name, pts in {
                    "a": [(max(2, int(dw * 0.18)) // 2, 0)], }.items():
                    pass
                draw_digit(d2, px, y, dw, dh, "8", ghost_col, ghost=False)
                # redraw only unlit segments in ghost colour: draw all, lit pass below covers lit ones
    d2 = ImageDraw.Draw(img, "RGBA")
    for px, ch in positions:
        if ch == ":":
            r = max(2 * S, int(dw * 0.11))
            for fy in (0.30, 0.70):
                d2.ellipse([px, y + dh * fy - r, px + 2 * r, y + dh * fy + r], fill=colour)
        elif ch in ",.":
            r = max(2 * S, int(dw * 0.10))
            d2.polygon([(px, y + dh - 2 * r), (px + 2 * r, y + dh - 2 * r), (px + r, y + dh + r)], fill=colour)
        else:
            draw_digit(d2, px, y, dw, dh, ch, colour)
    return total

def seg_width(text, dw, spacing=None):
    if spacing is None:
        spacing = int(dw * 0.28)
    cur = 0
    for ch in text:
        if ch == ":":
            cur += int(dw * 0.45) + spacing // 2
        elif ch in ",.":
            cur += int(dw * 0.35) + spacing // 2
        else:
            cur += dw + spacing
    return cur - spacing

# top row inside LCD: date left, battery blocks right
d.text((px0 + 14 * S, py0 + 16 * S), "THU 25 DEC", font=mono_b(21), fill=INK, anchor="la")
bx = px1 - 14 * S
by = py0 + 14 * S
bw, bh = 13 * S, 16 * S
for i in range(4):
    x1 = bx - (4 - i) * (bw + 3 * S)
    d.rectangle([x1, by, x1 + bw, by + bh], outline=INK, width=2 * S)
    if i < 2:
        d.rectangle([x1 + 2 * S, by + 2 * S, x1 + bw - 2 * S, by + bh - 2 * S], fill=INK)
d.text((bx, by + bh + 4 * S), "BATT", font=cond_m(11), fill=INK, anchor="ra")

# main time, seven segment, centred in panel
tw = seg_width("07:11", 46 * S)
draw_seg_number(cx - tw // 2, py0 + 46 * S, "07:11", 46 * S, 92 * S)

# day progress line under time (sun arc, Casio style: a rule with a block marker)
ly = py0 + 150 * S
d.line([px0 + 16 * S, ly, px1 - 16 * S, ly], fill=INK, width=2 * S)
mx = px0 + 16 * S + int((px1 - px0 - 32 * S) * 0.92)
d.rectangle([mx - 5 * S, ly - 5 * S, mx + 5 * S, ly + 5 * S], fill=INK)
d.text((px0 + 16 * S, ly + 5 * S), "SUNRISE", font=cond_m(10), fill=INK, anchor="la")
d.text((px1 - 16 * S, ly + 5 * S), "SUNSET", font=cond_m(10), fill=INK, anchor="ra")

# zones: printed blue labels, segmented times
labels = ["DXB", "DEL", "SIN", "MEL"]
zones = ["23:11", "00:41", "03:11", "06:11"]
col_w = (px1 - px0) / 4
zy = py0 + 178 * S
for i, (lab, z) in enumerate(zip(labels, zones)):
    ccx = px0 + col_w * i + col_w / 2
    d.text((ccx, zy), lab, font=cond_b(17), fill=BLUE, anchor="mm")
    zw = seg_width(z, 11 * S, spacing=int(11 * S * 0.22))
    draw_seg_number(int(ccx - zw // 2), int(zy + 13 * S), z, 11 * S, 25 * S)

# divider
dy = py0 + 224 * S
d.line([px0 + 14 * S, dy, px1 - 14 * S, dy], fill=INK, width=2 * S)

# bottom row: temperature left, steps right
by2 = dy + 12 * S
tw2 = seg_width("8", 18 * S)
draw_seg_number(px0 + 22 * S, by2, "8", 18 * S, 34 * S)
d.text((px0 + 22 * S + tw2 + 6 * S, by2 + 10 * S), "\u00b0C", font=mono_b(16), fill=INK, anchor="lm")

# weather condition icon (partly cloudy in this sample) filling the
# white space in the temperature cell: sun ring top left, solid cloud.
icon_cx = px0 + 108 * S
icon_cy = by2 + 17 * S
sun_x, sun_y = icon_cx - 21 * S, icon_cy - 11 * S
for k in range(8):
    import math as _m
    a = k * _m.pi / 4
    d.line([sun_x + 11 * S * _m.cos(a), sun_y + 11 * S * _m.sin(a),
            sun_x + 15 * S * _m.cos(a), sun_y + 15 * S * _m.sin(a)], fill=INK, width=2 * S)
d.ellipse([sun_x - 8 * S, sun_y - 8 * S, sun_x + 8 * S, sun_y + 8 * S], outline=INK, width=2 * S)
d.ellipse([icon_cx - 27 * S, icon_cy - 3 * S, icon_cx - 5 * S, icon_cy + 19 * S], fill=INK)
d.ellipse([icon_cx - 14 * S, icon_cy - 16 * S, icon_cx + 16 * S, icon_cy + 14 * S], fill=INK)
d.ellipse([icon_cx + 3 * S, icon_cy - 5 * S, icon_cx + 27 * S, icon_cy + 17 * S], fill=INK)
d.rectangle([icon_cx - 27 * S, icon_cy + 7 * S, icon_cx + 27 * S, icon_cy + 19 * S], fill=INK)
sw = seg_width("8,225", 18 * S, spacing=int(18 * S * 0.22))
draw_seg_number(px1 - 22 * S - sw, by2, "8,225", 18 * S, 34 * S, spacing=int(18 * S * 0.22))
mid = (px0 + px1) // 2
d.line([mid, dy + 6 * S, mid, by2 + 34 * S], fill=INK, width=1 * S)

img = img.resize((832, 832), Image.LANCZOS)
out = "/home/hatch/workspace/garmin-athlete-os-watchface/casio-round2-preview.png"
img.save(out)
print(out)
