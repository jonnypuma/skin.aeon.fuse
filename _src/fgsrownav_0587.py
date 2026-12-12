# -*- coding: utf-8 -*-
"""0.58.7 Left / Right in every Fusion button row (user: "i am not able to navigate to the refresh button on the item
information page"). Kodi does not hand Left / Right on between buttons that each sit in a group of their own inside a
grouplist, so the focus stayed on the first button. fgsinfonav_05657.py fixed the main row of the information page only;
this gives the same explicit moves to its More row (9100) and to every other Fusion row built that way: the nearest
neighbour whose group condition holds and that is visible and enabled; past the end = the row's own onleft / onright.
Rows are found by their shape, so a new one is picked up too;
rows whose buttons already have moves of their own (Versions manager, keyboard) are left alone. Re-run after the generators of these pages. Repeatable."""
import glob
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
SKIP = {'Aeon_H_Shelf'}          # Home categories: not a Fusion row, left alone
NAV = r'<on(?:left|right)(?: condition="[^"]*")?>[^<]*</on(?:left|right)>'


def end(t, i):
    """end of the control that starts at i"""
    n = 0
    for m in re.compile(r'<control\b[^>]*?(/?)>|</control>').finditer(t, i):
        if m.group(0) == '</control>':
            n -= 1
        elif not m.group(1):
            n += 1
        if n == 0:
            return m.end()
    raise SystemExit('fgsrownav: no end at %d' % i)


def children(g):
    out, i = [], g.index('>') + 1
    while True:
        k = g.find('<control ', i)
        if k < 0:
            return out
        e = end(g, k)
        out.append((k, e))
        i = e


def row(g):
    kids = children(g)
    head = g[:kids[0][0]] if kids else g
    if '<orientation>horizontal</orientation>' not in head:
        return g
    btns = []
    for k, e in kids:
        c = g[k:e]
        if not c.startswith('<control type="group"'):
            continue
        b = re.findall(r'<control type="(?:button|radiobutton|togglebutton)" id="(\d+)">', c)
        if len(b) != 1:
            continue
        v = re.match(r'<control type="group"[^>]*>(?:\s*<(?:left|top|width|height)>[^<]*</\w+>)*\s*<visible>([^<]*)</visible>', c)
        btns.append((k, e, b[0], v.group(1).strip() if v else 'true'))
    if len(btns) < 2:
        return g
    ids = [b[2] for b in btns]

    def test(b):
        c = 'Control.IsVisible(%s) + Control.IsEnabled(%s)' % (b[2], b[2])
        return c if b[3] in ('true', 'Control.IsEnabled(%s)' % b[2]) else '[%s] + %s' % (b[3], c)

    def moves(n, tag):
        seq = btns[n + 1:] if tag == 'onright' else btns[:n][::-1]
        out, no = [], []
        for b in seq:
            out.append('<%s condition="%s">%s</%s>' % (tag, ' + '.join(no + [test(b)]), b[2], tag))
            no.append('![%s]' % test(b))
        last = re.search(r'<%s>([^<]*)</%s>' % (tag, tag), head)
        last = last.group(1) if last else 'noop'
        out.append('<%s%s>%s</%s>' % (tag, ' condition="%s"' % ' + '.join(no) if no else '', last, tag))
        return ''.join(out)

    for n in reversed(range(len(btns))):
        k, e, bid, _ = btns[n]
        c = g[k:e]
        i = c.index('id="%s">' % bid) + len('id="%s">' % bid)
        j = end(c, c.rindex('<control ', 0, i))
        body = re.sub(NAV, '', c[i:j])
        g = g[:k] + c[:i] + moves(n, 'onleft') + moves(n, 'onright') + body + c[j:] + g[e:]
    print('   row of', ' '.join(ids))
    return g


def main():
    for f in ('Includes_FGSWin.xml', 'Includes_VideoInfo.xml', 'Includes_MusicInfo.xml'):
        p = os.path.join(D, f)
        s = old = io.open(p, encoding='utf-8').read()
        print(f)
        incs = [(m.start(), m.group(1)) for m in re.finditer(r'<include name="([^"]+)"', s)] + [(len(s), '')]
        for (a, name), (z, _) in reversed(list(zip(incs, incs[1:]))):
            if 'FGS' not in name or name in SKIP:
                continue
            seg = s[a:z]
            for m in reversed(list(re.finditer(r'<control type="grouplist" id="\d+"[^>]*>', seg))):
                e = end(seg, m.start())
                g = seg[m.start():e]
                if name == 'VidInfo_PageFGS' and 'id="9000"' in m.group(0):
                    continue                                   # fgsinfonav_05657.py
                if '<!--rownav-->' not in g and re.search(r'<on(?:left|right)\b', g[children(g)[0][0]:] if children(g) else ''):
                    print('   has its own moves, left alone:', name, m.group(0)[-12:])
                    continue
                new = row(g.replace('<!--rownav-->', ''))
                if new != g.replace('<!--rownav-->', '') or '<!--rownav-->' in g:
                    print('  ', name, m.group(0)[-12:])
                    new = new.replace(m.group(0), m.group(0) + '<!--rownav-->', 1)
                seg = seg[:m.start()] + new + seg[e:]
            s = s[:a] + seg + s[z:]
        if s != old:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


if __name__ == '__main__':
    main()
