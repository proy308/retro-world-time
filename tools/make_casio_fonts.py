#!/usr/bin/env python3
"""Generate Connect IQ custom fonts (AngelCode BMFont text format + PNG)
from TTFs with PIL. Metrics come from the TTF itself via FreeType (PIL),
so every advance/offset written to the .fnt is measured, not estimated."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.expanduser("~/workspace/garmin-athlete-os-watchface/resources/fonts")
NOTO = "/usr/share/fonts/truetype/noto"

def build(name, ttf, size, charset, target_width=None, target_str=None):
    font = ImageFont.truetype(ttf, size)
    ascent, descent = font.getmetrics()
    line_height = ascent + descent
    # optional: rescale size so target_str measures target_width
    if target_width and target_str:
        w = font.getlength(target_str)
        new_size = int(size * target_width / w)
        font = ImageFont.truetype(ttf, new_size)
        ascent, descent = font.getmetrics()
        line_height = ascent + descent
        size = new_size
        print(f"{name}: resized to {size}px, '{target_str}' = {font.getlength(target_str):.1f}px wide")
    glyphs = {}
    canvas = Image.new("L", (size * 2, line_height * 2), 0)
    cd = ImageDraw.Draw(canvas)
    for ch in sorted(set(charset)):
        adv = round(font.getlength(ch))
        if ch == ' ':
            glyphs[ch] = (None, 0, 0, 0, 0, adv)
            continue
        cd.rectangle((0, 0, canvas.width, canvas.height), fill=0)
        cd.text((0, 0), ch, font=font, fill=255, anchor="la")
        bbox = canvas.getbbox()
        if bbox is None:
            glyphs[ch] = (None, 0, 0, 0, 0, adv)
            continue
        x0, y0, x1, y1 = bbox
        tile = canvas.crop(bbox).copy()
        glyphs[ch] = (tile, x1 - x0, y1 - y0, x0, y0, adv)
    # shelf-pack into a 512-wide atlas
    atlas_w = 512
    x = y = 1
    row_h = 0
    placed = {}
    tmp = Image.new("RGBA", (atlas_w, 4096), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    for ch, (tile, gw, gh, xo, yo, adv) in glyphs.items():
        if tile is None or gw == 0 or gh == 0:
            placed[ch] = (0, 0, 0, 0, 0, 0, adv)
            continue
        if x + gw + 1 > atlas_w:
            x = 1
            y += row_h + 1
            row_h = 0
        white = Image.new("RGBA", (gw, gh), (255, 255, 255, 255))
        tmp.paste(white, (x, y), tile)
        placed[ch] = (x, y, gw, gh, xo, yo, adv)
        x += gw + 1
        row_h = max(row_h, gh)
    atlas_h = y + row_h + 1
    atlas = tmp.crop((0, 0, atlas_w, atlas_h))
    png_name = f"{name}.png"
    atlas.save(os.path.join(OUT, png_name))
    lines = []
    lines.append(f'info face="{name}" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=1,1 outline=0')
    lines.append(f'common lineHeight={line_height} base={ascent} scaleW={atlas_w} scaleH={atlas_h} pages=1 packed=0 alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0')
    lines.append(f'page id=0 file="{png_name}"')
    lines.append(f'chars count={len(placed)}')
    for ch, (px, py, pw, ph, xo, yo, adv) in sorted(placed.items(), key=lambda kv: ord(kv[0])):
        lines.append(f'char id={ord(ch)} x={px} y={py} width={pw} height={ph} xoffset={xo} yoffset={yo} xadvance={adv} page=0 chnl=15')
    with open(os.path.join(OUT, f"{name}.fnt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{name}: size={size} lineHeight={line_height} base={ascent} atlas={atlas_w}x{atlas_h} glyphs={len(placed)}")

DIGITS = "0123456789:"
build("casiodate", f"{NOTO}/NotoSansMono-Bold.ttf", 24, "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ")
build("casiolabel", f"{NOTO}/NotoSans-CondensedBold.ttf", 24, "ABCDEFGHIJKLMNOPQRSTUVWXYZ ")
build("casiosmall", f"{NOTO}/NotoSans-CondensedMedium.ttf", 13, "ABCDEFGHIJKLMNOPQRSTUVWXYZ ")
build("casiomid", f"{NOTO}/NotoSans-CondensedMedium.ttf", 16, "ABCDEFGHIJKLMNOPQRSTUVWXYZ ")
build("casiounit", f"{NOTO}/NotoSansMono-Bold.ttf", 16, "°C")
