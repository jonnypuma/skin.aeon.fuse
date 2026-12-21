# -*- coding: utf-8 -*-
"""0.58.12 clipping fix for the hits clip_audit.py found (user 2026-12-17: "please make it a rule to check for clipping").

Kodi clips a container's items to the container's rectangle, so a focus frame drawn outside the item cell is cut where
the cell meets the list edge (box shots: the versions manager frame lost its top edge in all four looks).
Fix without moving anything on screen: the list's rectangle grows by the frame's overhang on the leading side(s)
(left / top move out, width / height grow) and every item layout is wrapped in a group shifted back in by the same
amount, so each item draws where it did and the clip edge now lies outside the frame. Across the scroll direction the
trailing side grows too (the strip under the Showcase card was 4 px short at the bottom). A panel keeps its column /
row count (asserted).
Repeatable (marker in the list head). Run after focussweep_05812.py (geometry only; focussweep's colour strings sit
inside the wrapped layouts untouched, so re-running focussweep afterwards still works)."""
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clip_audit as CA  # noqa: E402

SKIN = os.path.join(HERE, '..', '1080i')
MARK = '<!-- 0.58.12 clipfix -->'
# (file, include name or None for the whole file, list id, how many such containers are expected there)
TARGETS = [
    ('Includes_VidMgr.xml', 'VidMgr_PageFG', '50', 1),
    ('Includes_VidMgr.xml', 'VidMgr_PageAG', '50', 1),
    ('Includes_VidMgr.xml', 'VidMgr_PageAeon', '50', 1),
    ('Includes_FGSWin.xml', 'FGS_Recordings', '50', 1),
    ('Includes_FGSWin.xml', 'PVRGrpMgr_PageFGS', '11', 1),
    ('Includes_FGSWin.xml', 'PVRGrpMgr_PageFGS', '12', 1),
    ('Includes_VideoInfo.xml', 'VidInfo_PageFGS', '50', 2),   # film/show cast + the set's films
    ('Includes_Aeon_Showcase.xml', 'PSC_Views', '542', 1),
    ('Custom_1180_Person.xml', None, '5102', 1),
    ('Includes_Aeon_Home.xml', 'Aeon_Home', '9441', 1),
]
CONT = (r'<control (?:type="(?:list|fixedlist|wraplist|panel)" id="%(id)s"'
        r'|id="%(id)s" type="(?:list|fixedlist|wraplist|panel)")>')   # both attribute orders occur


def span_include(t, name):
    if name is None:
        return 0, len(t)
    a = t.index('<include name="%s"' % name)
    i, depth = a, 0
    for m in re.finditer(r'<include\b[^>]*?(/?)>|</include>', t[a:]):
        s = m.group(0)
        if s.startswith('</'):
            depth -= 1
        elif not m.group(1):
            depth += 1
        if depth == 0:
            return a, a + m.end()
    raise ValueError(name)


def span_control(t, a):
    depth = 0
    for m in re.finditer(r'<control\b[^>]*?(/?)>|</control>', t[a:]):
        s = m.group(0)
        if s.startswith('</'):
            depth -= 1
        elif not m.group(1):
            depth += 1
        if depth == 0:
            return a + m.end()
    raise ValueError(a)


def overhang(el):
    """frame overhang (left, top, right, bottom) against the cell, and (across-axis) against the list"""
    lw, lh = CA.num(el, 'width'), CA.num(el, 'height')
    ori = (el.findtext('orientation') or 'vertical').strip()
    L = T = 0
    R = B = 0
    for lay in ('itemlayout', 'focusedlayout'):
        for lo in el.findall(lay):
            cw, ch = int(lo.get('width', lw)), int(lo.get('height', lh))
            for c, x, y, w, h in CA.walk(lo, 0, 0, cw, ch):
                k = CA.kind(c)
                if not k or k[0] != 'FRAME':
                    continue
                L, T = max(L, -x), max(T, -y)
                if ori == 'horizontal':
                    B = max(B, y + h - lh)
                else:
                    R = max(R, x + w - lw)
    return ori, lw, lh, L, T, R, B


def set_tag(head, tag, val):
    pat = r'<%s>(-?\d+)</%s>' % (tag, tag)
    assert len(re.findall(pat, head)) == 1, (tag, head[:300])
    return re.sub(pat, '<%s>%d</%s>' % (tag, val, tag), head)


def fix_one(x):
    el = ET.fromstring(x)
    if MARK in x:
        return x, None
    ori, lw, lh, L, T, R, B = overhang(el)
    if not (L or T or R or B):
        return x, 'nothing to do'
    k = min(x.find('<itemlayout'), x.find('<focusedlayout'))
    head, body = x[:k], x[k:]
    left, top = CA.num(el, 'left'), CA.num(el, 'top')
    nw, nh = lw + L + R, lh + T + B
    if el.get('type') == 'panel':
        lo = el.find('itemlayout')
        cw, ch = int(lo.get('width')), int(lo.get('height'))
        if ori == 'vertical':
            assert nw // cw == lw // cw, ('panel columns change', lw, nw, cw)
        else:
            assert nh // ch == lh // ch, ('panel rows change', lh, nh, ch)
    head = set_tag(head, 'left', left - L)
    head = set_tag(head, 'top', top - T)
    head = set_tag(head, 'width', nw)
    head = set_tag(head, 'height', nh)
    head = head.replace('<height>%d</height>' % nh, '<height>%d</height>%s' % (nh, MARK), 1)

    def wrap(m):
        open_tag, inner, close = m.group(1), m.group(2), m.group(3)
        w = re.search(r'width="(\d+)"', open_tag).group(1)
        h = re.search(r'height="(\d+)"', open_tag).group(1)
        return ('%s<control type="group"><left>%d</left><top>%d</top><width>%s</width><height>%s</height>%s</control>%s'
                % (open_tag, L, T, w, h, inner, close))
    body, n = re.subn(r'(<(?:itemlayout|focusedlayout)\b[^>]*>)(.*?)(</(?:itemlayout|focusedlayout)>)', wrap, body,
                      flags=re.S)
    assert n >= 1
    return head + body, 'shift L%d T%d, grow R%d B%d (%d layouts)' % (L, T, R, B, n)


def main():
    files = {}
    for f, inc, lid, want in TARGETS:
        p = os.path.join(SKIN, f)
        t = files.get(p) or io.open(p, encoding='utf-8').read()
        a, b = span_include(t, inc)
        seg = t[a:b]
        starts = [m.start() for m in re.finditer(CONT % {'id': lid}, seg)]
        assert len(starts) == want, (f, inc, lid, len(starts))
        for s in reversed(starts):
            e = span_control(seg, s)
            new, msg = fix_one(seg[s:e])
            seg = seg[:s] + new + seg[e:]
            print('%s | %s | %s: %s' % (f, inc, lid, msg or 'already done'))
        files[p] = t[:a] + seg + t[b:]
    for p, t in files.items():
        ET.fromstring(t.encode('utf-8'))
        io.open(p, 'w', encoding='utf-8', newline='').write(t)


if __name__ == '__main__':
    main()
