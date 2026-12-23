# -*- coding: utf-8 -*-
"""Clipping audit (0.58.12, user 2026-12-17: "please make it a rule to check for clipping").

Kodi clips everything a container draws (list, fixedlist, wraplist, panel) to the container's own rectangle. A focus
ring, frame, outline or shadow placed outside the item cell (negative left/top, or past the cell's width/height) is cut
off where the cell meets the list edge: the Showcase ring sat 3 px above its card and lost its top edge.

For every container with numeric sizes this walks itemlayout / focusedlayout, adds up group offsets and reports
controls that reach outside:
  CLIP  across the scroll direction (vertical list: left/right, horizontal: top/bottom) past the list's own size:
        cut on every item.
  EDGE  along the scroll direction outside the cell: cut whenever the item sits in the first or last slot
        (always for a fixedlist whose focus position is 0, and for the focused item of a plain list at the top).
Each hit is a FRAME (ring / outline / frame / focus / bar / mark texture), SHADOW (sh*, shadow) or OTHER.
FRAME CLIP / EDGE must be fixed (draw the frame inside the item, concentric: see the curvature rule); SHADOW hits are
a design call (a clipped shadow shows a hard edge), OTHER is listed for a look.
Static only: $PARAM / $VAR sizes, zoom animations and includes inside a layout are not followed; a screenshot check
of every changed screen stays part of the rule.

Usage: python _src/clip_audit.py [--all] [file ...]   (default: FRAME hits only, all 1080i/*.xml)"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.join(HERE, '..', '1080i')
CONTAINERS = ('list', 'fixedlist', 'wraplist', 'panel')
FRAME_RE = re.compile(r'ring|outline|frame|focus|fgs_bar|_fr\.png|mark|border', re.I)
SHADOW_RE = re.compile(r'(^|/)sh\w*\.png|shadow|glow|\$VAR\[\w*_sh', re.I)
# hits looked at on box shots and left as they are: (file, list id) -> why
REVIEWED = {
    ('Includes_Fused.xml', '528'): 'progress badge overhangs only on the item that already runs off the strip',
    ('Includes_Fused.xml', '529'): 'progress badge overhangs only on the item that already runs off the strip',
    ('Includes_Aeon_Home.xml', '9441'): 'focused tile never reaches the list end (13.75 tiles wide)',
    ('Custom_1180_Person.xml', '5102'): 'timeline dots 20 px apart, the list end is never a focused dot',
}


def num(el, tag):
    c = el.find(tag)
    if c is None or c.text is None:
        return None
    s = c.text.strip()
    return int(s) if re.fullmatch(r'-?\d+', s) else 'x'


def rect(el, pw, ph):
    """(x, y, w, h) of a control inside a parent of size pw x ph, or None when not numeric"""
    l, t, w, h, r, b = (num(el, k) for k in ('left', 'top', 'width', 'height', 'right', 'bottom'))
    if 'x' in (l, t, w, h, r, b):
        return None
    if w is None:
        w = (pw - (l or 0) - (r or 0)) if pw is not None else None
    if h is None:
        h = (ph - (t or 0) - (b or 0)) if ph is not None else None
    if l is None:
        l = (pw - r - w) if (r is not None and pw is not None and w is not None) else 0
    if t is None:
        t = (ph - b - h) if (b is not None and ph is not None and h is not None) else 0
    if w is None or h is None:
        return None
    return l, t, w, h


def kind(el):
    tex = ' '.join((x.text or '') for x in el.iter() if x.tag in ('texture', 'texturefocus', 'texturenofocus'))
    if not tex.strip():
        return None
    if SHADOW_RE.search(tex):
        return 'SHADOW', tex.strip()
    if FRAME_RE.search(tex):
        return 'FRAME', tex.strip()
    return 'OTHER', tex.strip()


def walk(el, ox, oy, pw, ph):
    for c in el.findall('control'):
        if (c.findtext('visible') or '').strip().lower().startswith('false'):
            continue                                   # dead code (visible false + ...)
        r = rect(c, pw, ph)
        if r is None:
            continue
        x, y, w, h = ox + r[0], oy + r[1], r[2], r[3]
        if c.get('type') == 'group':
            yield from walk(c, x, y, w, h)
        elif c.get('type') == 'image':
            yield c, x, y, w, h


def audit(path, show_all):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        print('parse error', path, e)
        return []
    out = []
    parents = {c: p for p in root.iter() for c in p}
    for lst in root.iter('control'):
        if lst.get('type') not in CONTAINERS:
            continue
        lw, lh = num(lst, 'width'), num(lst, 'height')
        if not isinstance(lw, int) or not isinstance(lh, int):
            continue
        ori = (lst.findtext('orientation') or ('vertical' if lst.get('type') != 'panel' else 'vertical')).strip()
        name = lst.get('id') or '-'
        inc = lst
        while inc in parents and inc.tag != 'include':
            inc = parents[inc]
        where = inc.get('name') if inc.tag == 'include' else os.path.basename(path)
        for lay in ('itemlayout', 'focusedlayout'):
            for L in lst.findall(lay):
                cw = int(L.get('width')) if (L.get('width') or '').lstrip('-').isdigit() else lw
                ch = int(L.get('height')) if (L.get('height') or '').lstrip('-').isdigit() else lh
                for c, x, y, w, h in walk(L, 0, 0, cw, ch):
                    k = kind(c)
                    if not k or (k[0] != 'FRAME' and not show_all):
                        continue
                    hits = []
                    if ori == 'horizontal':
                        if y < 0 or y + h > lh:
                            hits.append('CLIP top/bottom (y %d..%d, list h %d)' % (y, y + h, lh))
                        if x < 0 or x + w > cw:
                            hits.append('EDGE left/right (x %d..%d, cell w %d)' % (x, x + w, cw))
                    else:
                        if x < 0 or x + w > lw:
                            hits.append('CLIP left/right (x %d..%d, list w %d)' % (x, x + w, lw))
                        if y < 0 or y + h > ch:
                            hits.append('EDGE top/bottom (y %d..%d, cell h %d)' % (y, y + h, ch))
                    for hit in hits:
                        out.append((k[0], hit.split()[0], os.path.basename(path), where, name, lay, hit, k[1][:60]))
    return out


# a button's texture FILE takes no $VAR / $INFO (its colour does): the control then has no focus bar at all. It happened
# in 0.23.0 (100 buttons) and again with the rating card (0.59.0), so it is checked here. Use a load-time include.
BUTTON_VAR_OK = {
    ('Includes_Settings.xml', '$VAR[Aeon_FuseBox12]'): 'settings level button: only its resting box, never drawn; its focus bar is an include',
}


def button_textures(files):
    import io
    import re
    for path in files:
        text = io.open(path, encoding='utf-8').read()
        for m in re.finditer(r'<texture(?:no)?focus\b[^>]*>\s*(\$(?:VAR|INFO)\[[^<]*)<', text):
            yield os.path.basename(path), text.count('\n', 0, m.start()) + 1, m.group(1)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    show_all = '--all' in sys.argv
    files = a or sorted(glob.glob(os.path.join(SKIN, '*.xml')))
    rows = []
    for f in files:
        rows += audit(f, show_all)
    rows.sort()
    seen = [r for r in rows if (r[2], r[4]) in REVIEWED]
    rows = [r for r in rows if (r[2], r[4]) not in REVIEWED]
    for r in rows:
        print('%-6s %-4s %s | %s | list %s %s | %s | %s' % r)
    for k in sorted({(r[2], r[4]) for r in seen}):
        print('reviewed %s list %s: %s' % (k[0], k[1], REVIEWED[k]))
    from collections import Counter
    for name, line, var in button_textures(files):
        if (name, var) in BUTTON_VAR_OK:
            print('reviewed %s line %d: %s' % (name, line, BUTTON_VAR_OK[(name, var)]))
        else:
            rows.append(('BUTTON', '$VAR'))
            print('BUTTON $VAR %s line %d: %s is not read in a button texture' % (name, line, var))
    print('--', dict(Counter((r[0], r[1]) for r in rows)) or 'no open hits', '| reviewed', len(seen))


if __name__ == '__main__':
    main()
