import json
src = open('tools/make_casio_fonts.py').read()
exec(src[:src.index('build("casiodate"')])
DSEG = 'tools/fonts-src/DSEG7Classic-Bold.ttf'
CH = '0123456789:.- '
build('dsegtime', DSEG, 100, CH)
build('dsegzone', DSEG, 23, CH)
build('dsegval', DSEG, 41, CH)
build('dsegstep', DSEG, 33, CH)

# DSEG's decimal point has zero advance in the TTF (it shares the digit
# cell); Garmin rejects zero-advance glyphs, so give '.' a real advance.
import re
for _name, _size in [('dsegtime', 100), ('dsegzone', 23), ('dsegval', 41), ('dsegstep', 33)]:
    _p = f'resources/fonts/{_name}.fnt'
    _s = open(_p).read()
    def _fix(m, size=_size):
        w = int(m.group(3))
        return (f'char id=46 x={m.group(1)} y={m.group(2)} width={w} height={m.group(4)} '
                f'xoffset={m.group(5)} yoffset={m.group(6)} xadvance={w + max(2, size // 6)}')
    _s = re.sub(r'char id=46 x=(\d+) y=(\d+) width=(\d+) height=(\d+) xoffset=(-?\d+) yoffset=(-?\d+) xadvance=0', _fix, _s)
    open(_p, 'w').write(_s)
