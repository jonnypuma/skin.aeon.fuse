"""0.57.1 chipw (user, 2026-12-06: "check the chips for clipping, i see them"): in the Fused Glass list rows the audio
chip is 112 wide and "DTS-HD MA 5.1" / "DTS-HD MA 2.0" filled it edge to edge. The audio chip (image and its label)
becomes 124 wide; the chips after it in the same group move 12 right. A group whose first chip has room on its left
(right-aligned rows: List, Low list, Compact list ...) moves 12 left, so it still ends before the run time; a group that
starts right after the date (the season list's / set's episodes, Episode list) or under the title (Episode combined)
keeps its start and grows to the right. Lists 510 527 511 524 5121 5171 538. Run after rowtime_0571. Repeatable."""
import os
import re
import xml.etree.ElementTree as ET

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
LISTS = ('510', '527', '511', '524', '5121', '5171', '538')
OLD, NEW = 112, 124
D = NEW - OLD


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


def setn(c, n, v):
    el = c.find(n)
    if el is None:
        el = ET.SubElement(c, n)
    el.text = str(v)


def is_chip(c):
    return c.get('type') == 'image' and (c.findtext('texture') or '').endswith('fg/e8.png') and num(c, 'height') in (23, 24, 26)


def containers(e, ox=0, oy=0, out=None):
    """(container, abs x, abs y) for the layout and every group in it"""
    out.append((e, ox, oy))
    for c in e.findall('control'):
        if c.get('type') == 'group':
            containers(c, ox + num(c, 'left'), oy + num(c, 'top'), out)
    return out


def all_labels(e, ox=0, oy=0, out=None):
    for c in e.findall('control'):
        if c.get('type') == 'group':
            all_labels(c, ox + num(c, 'left'), oy + num(c, 'top'), out)
        elif c.get('type') == 'label':
            out.append((c, ox + num(c, 'left'), oy + num(c, 'top')))
    return out


def fix(e):
    changed = False
    labels = all_labels(e, out=[])
    for box, bx, by in containers(e, out=[]):
        kids = box.findall('control')
        chips = [k for k in kids if is_chip(k)]
        wide = [k for k in chips if num(k, 'width') == OLD]
        if not wide:
            continue
        for a in wide:
            ax, ay, ah = num(a, 'left'), num(a, 'top'), num(a, 'height')
            for k in kids:
                if k.get('type') not in ('image', 'label') or num(k, 'top') != ay or num(k, 'height') != ah:
                    continue
                if num(k, 'left') == ax and num(k, 'width') == OLD:
                    setn(k, 'width', NEW)
                elif num(k, 'left') > ax:
                    setn(k, 'left', num(k, 'left') + D)
            changed = True
        # room on the left of the group's first chip?
        first = min(num(k, 'left') for k in chips)
        cy = num(chips[0], 'top')
        fx, fy = bx + first, by + cy
        gap = 999
        for lab, lx, ly in labels:
            w = num(lab, 'width')
            if lab in kids or not w or lx >= fx or ly + num(lab, 'height') <= fy or ly >= fy + num(chips[0], 'height'):
                continue
            if (lab.findtext('align') or 'left') == 'left':
                gap = min(gap, fx - (lx + w))
        if gap >= 2 * D and box is not e:
            setn(box, 'left', num(box, 'left') - D)
        elif gap >= 2 * D:
            for k in kids:
                if k.get('type') in ('image', 'label') and num(k, 'top') == cy and (is_chip(k) or k.get('type') == 'label') and num(k, 'left') >= first:
                    if k.get('type') == 'image' and not is_chip(k):
                        continue
                    setn(k, 'left', num(k, 'left') - D)
    return changed


def main():
    s = open(F, encoding='utf-8').read()
    if '<!-- chipw -->' in s:
        print('already done')
        return
    n = 0
    for cid in LISTS:
        k = re.search(r'<control type="(?:list|fixedlist|panel)" id="%s">' % cid, s)
        a = k.start()
        b = span(s, a)
        t = s[a:b]
        out, pos = '', 0
        for m in re.finditer(r'<(itemlayout|focusedlayout)\b[^>]*>.*?</\1>', t, re.S):
            e = parse(m.group(0))
            ch = fix(e)
            out += t[pos:m.start()] + (ET.tostring(e, encoding='unicode') if ch else m.group(0))
            pos = m.end()
            n += ch
        t = out + t[pos:]
        t = t.replace('>', '><!-- chipw -->', 1) if '<!-- chipw -->' not in t else t
        s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('layouts changed', n)


if __name__ == '__main__':
    main()
