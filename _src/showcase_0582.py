# -*- coding: utf-8 -*-
"""0.58.2 Fused Showcase (wraplist 523): three whole posters on each side of the big one (user 2026-12-09: "the
rightmost is cut" by the A-Z rail; "scale posters down a bit in size so you are showing three whole posters on each
side").
The side posters are drawn at 90 % (every position and size inside the side item's group scaled, the group centred
in the new 232 px cell, so the art, placeholder, dim cover and badges all shrink together); the list starts at x 62 and ends at 1813, before the
rail (1836); spotlight_0582 grows it only 6 px to the left (PADS), so no sliver of the poster before the first one
shows. Focus position 3 is kept; Kodi's page maths (int((1751 - 366) / 232) + 1 = 6) stay the same.
Run before spotlight_0582.py (it pads the list from the geometry in its spotpad marker). Repeatable."""
import io
import os
import re

SKIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(SKIN, '1080i', 'Includes_Fused.xml')
CELL, SCALE, LEFT, WIDTH = 232, 90, 62, 1751
MARK = '<!--sc0582-->'
WMARK = '<!--sc0582w-->'


def ctl_end(t, i):
    d = 0
    for m in re.finditer(r'<control\b|</control>', t[i:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return i + m.end()


def wrapover(t):
    """the stand-ins wrapover_0571 draws over the wrapped-round items left of the focus (ListItem(-1..-3)) take the
    new size and places: poster of item -k at LEFT + (3 - k) * CELL + the item's own group offset"""
    k = SCALE / 100.0
    def one(m):
        if WMARK in m.group(0):
            return m.group(0)
        n = -int(m.group(3))
        x = LEFT + (3 - n) * CELL + int(round(CELL / 2 - 110 * k))
        y = 160 + int(round(277 - 165 * k))
        return ('<control type="group">%s<left>%d</left><top>%d</top><visible>String.IsEmpty(Container(523).ListItem(%s)'
                % (WMARK, x, y, m.group(3)))
    t = re.sub(r'<control type="group">(?:<!--sc0582w-->)?<left>(-?\d+)</left><top>(\d+)</top><visible>String\.IsEmpty\('
               r'Container\(523\)\.ListItem\((-\d+)\)', one, t)
    # sizes inside each stand-in
    out, pos = [], 0
    for m in re.finditer(re.escape('<control type="group">' + WMARK), t):
        if m.start() < pos:
            continue
        e = ctl_end(t, m.start())
        g = t[m.start():e]
        if '<!--sc0582ws-->' not in g:
            v = g.index('</visible>') + len('</visible>')
            inner = re.sub(r'<(left|top|width|height)>(-?\d+)</\1>',
                           lambda x: '<%s>%d</%s>' % (x.group(1), int(round(int(x.group(2)) * k)), x.group(1)), g[v:])
            g = g[:v] + '<!--sc0582ws-->' + inner
        out.append((m.start(), e, g))
        pos = e
    for s, e, g in reversed(out):
        t = t[:s] + g + t[e:]
    return t


def main():
    t = io.open(P, encoding='utf-8', newline='').read()
    s = t.index('<control type="wraplist" id="523">')
    e = ctl_end(t, s)
    c = t[s:e]
    m = re.search(r'<!--spotpad (-?\d+),(\d+),(\d+),(\d+)-->', c[:c.index('<itemlayout')])
    if not m:
        raise SystemExit('Showcase list without its spotpad marker: run spotlight_0582.py first')
    if MARK not in c:
        c = c.replace(m.group(0), '<!--spotpad %d,%s,%d,%s-->' % (LEFT, m.group(2), WIDTH, m.group(4)), 1)
        c = c.replace('<itemlayout width="256" height="560">', '<itemlayout width="%d" height="560">' % CELL, 1)
        i = c.index('<itemlayout')
        g = i
        while True:                      # the item's own group, not a wrapper another generator adds (<!--spot-->)
            g = c.index('<control type="group">', g)
            if not c[:g].endswith('<!--spot-->'):
                break
            g += 1
        ge = ctl_end(c, g)
        grp = c[g:ge]
        k = SCALE / 100.0
        gl, gt = re.search(r'<left>(-?\d+)</left>', grp), re.search(r'<top>(-?\d+)</top>', grp)
        x0, y0 = int(gl.group(1)), int(gt.group(1))
        inner = grp[gt.end():]
        # every size and position inside the poster's group at SCALE (a fixed zoom animation was not applied to the
        # items left of the focus); the group moves so the poster stays centred in the cell (x CELL/2, y 277)
        inner = re.sub(r'<(left|top|width|height)>(-?\d+)</\1>',
                       lambda m: '<%s>%d</%s>' % (m.group(1), int(round(int(m.group(2)) * k)), m.group(1)), inner)
        nx = int(round(CELL / 2 - (128 - x0) * k))     # the poster (220 wide from x0) was centred on 128
        ny = int(round(277 - (277 - y0) * k))
        grp = '<control type="group">%s<left>%d</left><top>%d</top>' % (MARK, nx, ny) + inner
        c = c[:g] + grp + c[ge:]
        t = t[:s] + c + t[e:]
    t = wrapover(t)
    io.open(P, 'w', encoding='utf-8', newline='').write(t)
    print('showcase ok')


if __name__ == '__main__':
    main()
