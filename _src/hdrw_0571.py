"""0.57.1 hdrw (user, 2026-12-06: "why is the 4K HDR chip so incredibly wide?? seems to use the same chip width as the
version chip"): in the Fused Glass rows (List 510, Low list 527, Episode combined 538) the HDR chip and the SDR chip
had a fixed 100 px slot, made for "DV P7 FEL" (only the focused row shows a profile). Now the chip fits its text:
DV / HLG / SDR 52, HDR10 72, HDR10+ 80, DV with its profile 100; the chips after it move up by the difference
(conditional slides on each of them). Run after rowleft_0571. Repeatable."""
import os
import re
import xml.etree.ElementTree as ET

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
LISTS = ('510', '527', '538')
DVT = '[String.IsEqual(ListItem.HdrType,dolbyvision) | String.IsEqual(ListItem.HdrType,dv) | String.IsEqual(ListItem.HdrType,dovi)]'
PROF = '!String.IsEmpty(Window(Home).Property(aeon.dvp)) + String.IsEqual(ListItem.FileNameAndPath,Window(Home).Property(aeon.dvp.path))'
CLASSES = (  # width, condition
    (100, '[%s + %s]' % (DVT, PROF)),
    (80, 'String.IsEqual(ListItem.HdrType,hdr10plus)'),
    (72, '[String.IsEqual(ListItem.HdrType,hdr10) | String.IsEqual(ListItem.HdrType,hdr)]'),
    (52, '[[%s + ![%s]] | String.IsEqual(ListItem.HdrType,hlg)]' % (DVT, PROF)),
)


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


def is_box(c):
    return c.get('type') == 'image' and (c.findtext('texture') or '') == 'fg/e8.png' and num(c, 'width') == 100 and num(c, 'height') in (23, 24, 26)


def containers(e, ox=0, out=None):
    out.append((e, ox))
    for c in e.findall('control'):
        if c.get('type') == 'group':
            containers(c, ox + num(c, 'left'), out)
    return out


def slide(c, dx, cond):
    a = ET.SubElement(c, 'animation', {'effect': 'slide', 'start': '0,0', 'end': '%d,0' % dx, 'time': '0', 'condition': cond})
    a.text = 'Conditional'


def fix(e):
    ch = False
    # Episode combined: the audio label (inset 18 in a 124 chip since chipw) back to the chip's 6 px inset
    for box, bx in containers(e, out=[]):
        for k in box.findall('control'):
            if k.get('type') == 'label' and 'FG_EcAudio' in (k.findtext('label') or '') and num(k, 'width') == 100:
                img = next((i for i in box.findall('control') if i.get('type') == 'image' and num(i, 'width') == 124
                            and num(i, 'left') == num(k, 'left') - 18 and num(i, 'top') == num(k, 'top')), None)
                if img is not None:
                    k.find('left').text = str(num(img, 'left') + 6)
                    k.find('width').text = '112'
                    ch = True
    allc = containers(e, out=[])
    for box, bx in allc:
        kids = list(box)
        for img in [k for k in kids if k.tag == 'control' and is_box(k)]:
            x, y, h = num(img, 'left'), num(img, 'top'), num(img, 'height')
            lab = next((k for k in kids if k.tag == 'control' and k.get('type') == 'label' and num(k, 'top') == y
                        and (num(k, 'left'), num(k, 'width')) in ((x, 100), (x + 6, 88))), None)
            if lab is None:
                continue
            text = lab.findtext('label') or ''
            vis = img.findtext('visible') or ''
            if 'FG_L_HdrChip' in text:
                # four sizes of the pair, the chips after it in this group move up by the difference
                i = kids.index(img)
                box.remove(img)
                box.remove(lab)
                inset = num(lab, 'left') - x
                for w, cond in CLASSES:
                    for src in (img, lab):
                        c = parse(ET.tostring(src, encoding='unicode'))
                        c.find('width').text = str(w - 2 * inset if src is lab else w)
                        v = c.find('visible')
                        if v is None:
                            v = ET.SubElement(c, 'visible')
                            v.text = cond
                        else:
                            v.text = '[%s] + %s' % (v.text, cond) if v.text else cond
                        box.insert(i, c)
                        i += 1
                for k in box.findall('control'):
                    if k.get('type') in ('image', 'label') and num(k, 'top') == y and num(k, 'left') > x and 'FG_L_HdrChip' not in (k.findtext('label') or ''):
                        for w, cond in CLASSES[1:]:
                            slide(k, w - 100, '[%s] + %s' % (vis, cond) if vis else cond)
                ch = True
            elif text == 'SDR':
                img.find('width').text = '52'
                lab.find('width').text = '52'
                ax = bx + x
                for box2, bx2 in allc:
                    for k in box2.findall('control'):
                        if k is img or k is lab or k.get('type') not in ('image', 'label') or num(k, 'top') != y:
                            continue
                        if bx2 + num(k, 'left') > ax and (k.get('type') == 'label' or (k.findtext('texture') or '') == 'fg/e8.png'):
                            slide(k, -48, vis)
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
        if '<!-- hdrw -->' in t[:200]:
            continue
        out, pos = '', 0
        for m in re.finditer(r'<(itemlayout|focusedlayout)\b[^>]*>.*?</\1>', t, re.S):
            e = parse(m.group(0))
            ch = fix(e)
            out += t[pos:m.start()] + (ET.tostring(e, encoding='unicode') if ch else m.group(0))
            pos = m.end()
            n += ch
        t = out + t[pos:]
        t = t.replace('>', '><!-- hdrw -->', 1)
        s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('layouts changed', n)


if __name__ == '__main__':
    main()
