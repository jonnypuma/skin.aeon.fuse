"""0.57.1 rowtime (user, 2026-12-05, note on "Box shots 0.56.11": "general for most views: please vertically align the
chips with the duration/time-left. chips can remain the same size. so that it looks more like 02 Films Compact List
524"; picked "Time down to chips" so titles keep their whole line).
Fused Glass two-line rows with chips (List 510, Low list 527, Episode list 511, the season list's episodes 5121, the
set's films 5171): the run time / time left / watched-total and the mark move down to the chip line, centred on it.
Layouts without chips (seasons, shows) are left as they are.
Episode combined 538 ("chips aligned right in this view looks weird, would look better left aligned for this particular
view"): the chips start under the title (x 208) on their own line; its run time stays beside the grey line, since the
chip line has no room for it.
Run after the library generators (fg_lib*, rowchipsA_05653, rowsver_05653, ...). Repeatable."""
import os
import re
import xml.etree.ElementTree as ET

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
DOWN = ('510', '527', '511', '5121', '5171')
LEFT = {'538': 208}
MARKS = ('fg/ring/', 'aeon/icons/check.png', 'fg/circle.png')


def span(s, start):
    d = 0
    for m in re.finditer(r'<control\b|</control>', s[start:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return start + m.end()


def parse(x):
    p = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    p.feed(x)
    return p.close()


def num(c, n):
    try:
        return int(c.findtext(n) or 0)
    except ValueError:
        return 0


def walk(e, ox=0, oy=0, out=None):
    """(element, parent abs x, parent abs y) for every control"""
    for c in e.findall('control'):
        out.append((c, ox, oy))
        if c.get('type') == 'group':
            walk(c, ox + num(c, 'left'), oy + num(c, 'top'), out)
    return out


def is_chip(c):
    t = (c.findtext('texture') or '')
    return c.get('type') == 'image' and t.endswith('fg/e8.png') and num(c, 'height') in (23, 24, 26)


def set_top(c, v):
    el = c.find('top')
    if el is None:
        el = ET.SubElement(c, 'top')
    el.text = str(v)


def down(e):
    ctl = walk(e, out=[])
    cs = [oy + num(c, 'top') + num(c, 'height') / 2.0 for c, ox, oy in ctl if is_chip(c)]
    if not cs:
        return False
    chip_c = max(set(cs), key=cs.count)
    changed = False
    for c, ox, oy in ctl:
        lab = c.findtext('label') or ''
        tex = c.findtext('texture') or ''
        if (c.get('type') == 'label' and 'FG_L_RowRight' in lab) or (c.get('type') == 'image' and any(m in tex for m in MARKS)):
            cy = oy + num(c, 'top') + num(c, 'height') / 2.0
            dlt = int(round(chip_c - cy))
            if dlt:
                set_top(c, num(c, 'top') + dlt)
                changed = True
    return changed


def left(e, x0):
    changed = False
    for c, ox, oy in walk(e, out=[]):
        if c.get('type') != 'group':
            continue
        kids = c.findall('control')
        if not kids or not all(is_chip(k) or (k.get('type') == 'label' and num(k, 'height') in (23, 24, 26)) for k in kids):
            continue
        first = min(ox + num(c, 'left') + num(k, 'left') for k in kids if is_chip(k))
        if first != x0:
            el = c.find('left')
            el.text = str(num(c, 'left') + x0 - first)
            changed = True
        for a in c.findall('animation'):
            if a.get('effect') == 'slide' and 'PercentPlayed' in (a.get('condition') or ''):
                c.remove(a)
                changed = True
    return changed


def main():
    s = open(F, encoding='utf-8').read()
    n = 0
    for cid in DOWN + tuple(LEFT):
        k = re.search(r'<control type="(?:list|fixedlist|panel)" id="%s">' % cid, s)
        a = k.start()
        b = span(s, a)
        t = s[a:b]
        out, pos = '', 0
        for m in re.finditer(r'<(itemlayout|focusedlayout)\b[^>]*>.*?</\1>', t, re.S):
            e = parse(m.group(0))
            ch = down(e) if cid in DOWN else left(e, LEFT[cid])
            out += t[pos:m.start()] + (ET.tostring(e, encoding='unicode') if ch else m.group(0))
            pos = m.end()
            n += ch
        t = out + t[pos:]
        s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('layouts changed', n)


if __name__ == '__main__':
    main()
