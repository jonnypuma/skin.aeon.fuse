"""0.57.1 rowleft (user, 2026-12-06, canvas notes on List 510: "the media chips now look wrong when they are right
aligned. you can left align them and the duration/time left can be vertically aligned again"; on Episode combined:
"LEFT ALIGN THE MEDIAINFO CHIPS AGAIN"):
- List 510, a film's row: the chips start under the title (x 22), or after the version pill when the film has one
  (x 292); they stood at x 441. Episode rows keep theirs right after "Episode 3 · date".
- The run time / time left / watched-total and the mark go back to the middle of the row (rowtime_0571 had put them
  on the chip line) in List, Low list, Episode list and the season list's / set's episodes (510 527 511 5121 5171).
Run after rowtime_0571 and chipw_0571. Repeatable."""
import os
import re
import xml.etree.ElementTree as ET

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
LISTS = ('510', '527', '511', '5121', '5171')
MARKS = ('fg/ring/', 'aeon/icons/check.png', 'fg/circle.png')
FILM = '[String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,musicvideo)]'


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
    for c in e.findall('control'):
        out.append((c, ox, oy))
        if c.get('type') == 'group':
            walk(c, ox + num(c, 'left'), oy + num(c, 'top'), out)
    return out


def row_h(e):
    for c in e.findall('control'):
        t = c.findtext('texture') or ''
        if c.get('type') == 'image' and (t.startswith('fg/fx_') or t in ('fg/r18.png', 'fg/r16.png')):
            return num(c, 'height')
    return 0


def centre(e, h):
    if not h:
        return False
    ch = False
    for c, ox, oy in walk(e, out=[]):
        lab = c.findtext('label') or ''
        tex = c.findtext('texture') or ''
        if (c.get('type') == 'label' and 'FG_L_RowRight' in lab) or (c.get('type') == 'image' and any(m in tex for m in MARKS)):
            top = int(round(h / 2.0 - num(c, 'height') / 2.0)) - oy
            if num(c, 'top') != top:
                c.find('top').text = str(top)
                ch = True
    return ch


def film_left(e):
    """510: the film group's chips to x 22, or x 292 beside the version pill"""
    ch = False
    pill = None
    for c in e.findall('control'):
        if c.get('type') == 'image' and (c.findtext('texture') or '') == 'fg/e8.png' and num(c, 'width') == 260:
            pill = c.findtext('visible')
    # the SDR chip (image + label at the HDR chip's place, outside the chip groups, sdr527 / rowsver): film rows move it too
    for c in e.findall('control'):
        if c.get('type') in ('image', 'label') and num(c, 'left') == 499 and num(c, 'width') == 100 and c.find('animation') is None and                 ((c.findtext('texture') or '') == 'fg/e8.png' or (c.findtext('label') or '') == 'SDR'):
            for x, cond in ((22, '![%s]' % pill if pill else ''), (292, pill)):
                full = FILM + (' + ' + cond if cond else '')
                a = ET.SubElement(c, 'animation', {'effect': 'slide', 'start': '0,0', 'end': '%d,0' % (x - 441), 'time': '0', 'condition': full})
                a.text = 'Conditional'
                if not pill:
                    break
            ch = True
    for c in e.findall('control'):
        if c.get('type') == 'group' and (c.findtext('visible') or '') == FILM:
            if c.find('animation') is not None:
                continue
            first = min(num(k, 'left') for k, ox, oy in walk(c, out=[]) if k.get('type') == 'image' and (k.findtext('texture') or '').endswith('fg/e8.png'))
            for x, cond in ((22, '!' + '[%s]' % pill if pill else None), (292, pill)):
                a = ET.SubElement(c, 'animation', {'effect': 'slide', 'start': '0,0', 'end': '%d,0' % (x - first), 'time': '0'})
                if cond:
                    a.set('condition', cond)
                a.text = 'Conditional'
                if not pill:
                    break
            ch = True
    return ch


def main():
    s = open(F, encoding='utf-8').read()
    n = 0
    for cid in LISTS:
        k = re.search(r'<control type="(?:list|fixedlist|panel)" id="%s">' % cid, s)
        a = k.start()
        b = span(s, a)
        t = s[a:b]
        out, pos = '', 0
        # the row's height: its focus bar (unfocused rows have none: the focused layout of the same condition)
        hs = {}
        for m in re.finditer(r'<focusedlayout\b([^>]*)>.*?</focusedlayout>', t, re.S):
            hs[m.group(1).split('height=')[0] + m.group(1).split('condition=')[-1] if 'condition=' in m.group(1) else ''] = row_h(parse(m.group(0)))
        for m in re.finditer(r'<(itemlayout|focusedlayout)\b([^>]*)>.*?</\1>', t, re.S):
            e = parse(m.group(0))
            attrs = m.group(2)
            key = attrs.split('height=')[0] + attrs.split('condition=')[-1] if 'condition=' in attrs else ''
            ch = centre(e, hs.get(key) or max(hs.values()))
            if cid == '510':
                ch = film_left(e) or ch
            out += t[pos:m.start()] + (ET.tostring(e, encoding='unicode') if ch else m.group(0))
            pos = m.end()
            n += ch
        t = out + t[pos:]
        if '<!-- rowleft -->' not in t:
            t = t.replace('>', '><!-- rowleft -->', 1)
        s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('layouts changed', n)


if __name__ == '__main__':
    main()
