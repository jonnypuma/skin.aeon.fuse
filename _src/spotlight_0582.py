# -*- coding: utf-8 -*-
"""0.58.2 spotlight on the focused tile in the Fused Glass artwork views (user 2026-12-09, motion mockup idea 7:
"add Accent glow and lifted for artwork views. list views are unaffected", "Dim the rest <-- let this be a view
setting to enable/disable").

Per artwork view (panel / wraplist / fixedlist with an icon viewtype in Includes_Fused.xml):
  - focusedlayout: its content goes into a group raised 10 px (a Focus slide plays the lift, none with Reduce motion);
    under the main art image a soft gold glow (common/spot_glow.png, fg_mark) and a deep soft shadow
    (common/spot_shadow.png) 24 px lower, so the poster looks picked up;
  - itemlayout: over the main art image a dark cover (the art's own mask, or a rectangle) while the view has the focus
    and Skin.HasSetting(aeon.dimrest) (Skin settings > library views > Dim the other tiles, off by default).
Main art image = the largest aspectratio-scale background image of the layout. Idempotent: everything sits between
<!--spot--> markers and is rebuilt; --undo removes it."""
import io
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFilter

SKIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(SKIN, '1080i', 'Includes_Fused.xml')
MEDIA = os.path.join(SKIN, 'media', 'common')
VIEWS = (520, 521, 525, 526, 523, 528, 529, 530, 531, 534, 536)
LIFT = 6
GLOW = 36          # the halo fades out over this many px all round the art
BORDER = 60        # texture border: GLOW + the corner
PADS = {523: (6, 44)}   # Showcase: the poster before the first one ends 6 px left of the list (showcase_0582)
PAD = 44           # containers grow this much on every side (content moved in as much): Kodi clips a container to its
                   # own rectangle, and the halo of an edge tile would be cut off
ON = 'Skin.HasSetting(aeon.dimrest)'


def assets():
    """an even soft halo all round the art, like a soft shadow: a rounded rectangle the size of the art (r16) blurred
    so it fades smoothly to nothing over GLOW px. Drawn with border=BORDER so the falloff keeps its width on every
    tile size (the middle, hidden behind the art, stretches)"""
    W = 256
    im = Image.new('L', (W, W), 0)
    ImageDraw.Draw(im).rounded_rectangle((GLOW, GLOW, W - 1 - GLOW, W - 1 - GLOW), 16, fill=255)
    im = im.filter(ImageFilter.GaussianBlur(GLOW / 3.2))
    out = Image.new('RGBA', im.size, (255, 255, 255, 0))
    out.putalpha(im)
    out.save(os.path.join(MEDIA, 'spot_glow.png'))
    p = os.path.join(MEDIA, 'spot_shadow.png')
    if os.path.exists(p):
        os.remove(p)


def ctl_end(t, i):
    d = 0
    for m in re.finditer(r'<control\b|</control>', t[i:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return i + m.end()


def main_art(lay):
    """(start, end, left, top, w, h, mask, visible) of the largest scale background image in a layout body"""
    best = None
    for m in re.finditer(r'<control type="image">(?:(?!<control\b)(?!</control>).)*?</control>', lay, re.S):
        b = m.group(0)
        if 'background="true"' not in b or 'shimmer_band' in b:
            continue
        ar = re.search(r'<aspectratio[^>]*>\s*(\w+)', b)
        w, h = re.search(r'<width>(\d+)</width>', b), re.search(r'<height>(\d+)</height>', b)
        if not ar or ar.group(1) != 'scale' or not w or not h:
            continue
        a = int(w.group(1)) * int(h.group(1))
        if best is None or a > best[0]:
            lt = re.search(r'<left>(-?\d+)</left>', b)
            tp = re.search(r'<top>(-?\d+)</top>', b)
            mask = re.search(r'\sdiffuse="([^"]+)"', b)
            vis = ''.join(re.findall(r'<visible>.*?</visible>', b, re.S))
            best = (a, m.start(), m.end(), int(lt.group(1)) if lt else 0, int(tp.group(1)) if tp else 0,
                    int(w.group(1)), int(h.group(1)), mask.group(1) if mask else None, vis)
    return best[1:] if best else None


def focused(body, cid):
    art = main_art(body)
    if not art:
        return body, False
    s, e, x, y, w, h, mask, vis = art
    under = ('<!--spot--><control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
             '<texture border="%d" colordiffuse="b3e8b04b">common/spot_glow.png</texture>%s</control><!--/spot-->'
             % (x - GLOW, y - GLOW, w + 2 * GLOW, h + 2 * GLOW, BORDER, vis))
    body = body[:s] + under + body[s:]
    lift = ('<!--spot--><control type="group"><top>-%d</top><animation type="Focus" condition="!Skin.HasSetting('
            'aeon.reducemotion)"><effect type="slide" start="0,%d" end="0,0" time="170" tween="cubic" easing="out"/>'
            '</animation><!--/spot-->' % (LIFT, LIFT))
    return lift + body + '<!--spot--></control><!--/spot-->', True


def item(body, cid):
    art = main_art(body)
    if not art:
        return body
    s, e, x, y, w, h, mask, vis = art
    cover = ('<!--spot--><control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
             '<texture colordiffuse="8c000000">%s</texture><visible>%s + Control.HasFocus(%d)</visible></control><!--/spot-->'
             % (x, y, w, h, mask or 'common/white.png', ON, cid))
    if vis:
        cover = cover.replace('</control><!--/spot-->', '%s</control><!--/spot-->' % vis)
    return body[:e] + cover + body[e:]


GEOM = re.compile(r'<(left|top|width|height)>(-?\d+)</\1>')


def unpad(c):
    """the container as it was before pad(): geometry back from the marker, layout groups out"""
    m = re.search(r'<!--spotpad (-?\d+),(-?\d+),(-?\d+),(-?\d+)-->', c)
    if not m:
        return c
    old = dict(zip(('left', 'top', 'width', 'height'), m.groups()))
    head_end = c.index('<itemlayout')
    head = GEOM.sub(lambda g: '<%s>%s</%s>' % (g.group(1), old[g.group(1)], g.group(1)), c[:head_end])
    head = head.replace(m.group(0), '')
    return head + c[head_end:]


def counts(c, w, h):
    """Kodi's own page maths (CGUIBaseContainer / CGUIPanelContainer::CalculateLayout): along the scroll axis
    int((size - focused size) / item size) + 1, across it (panels) int(size / item size)"""
    il = re.search(r'<itemlayout width="(\d+)" height="(\d+)"', c)
    fl = re.search(r'<focusedlayout width="(\d+)" height="(\d+)"', c)
    iw, ih, fw, fh = int(il.group(1)), int(il.group(2)), int(fl.group(1)), int(fl.group(2))
    vert = '<orientation>horizontal</orientation>' not in c[:c.index('<itemlayout')]
    along = int((h - fh) / ih) + 1 if vert else int((w - fw) / iw) + 1
    across = (int(w / iw) if vert else int(h / ih)) if c.startswith('<control type="panel"') else 0
    return along, across


def pad(c, px=PAD, py=PAD):
    """grow the container by px on the left and py on the top, and on the right / bottom as much as the page maths
    allows (up to px / py; lists: nothing at the far end of their scroll axis), and move each layout's content in by
    px, py: the tiles stay where they were, nothing changes in paging or focus, the halo of an edge tile is not
    clipped. Returns (container, None) or (container unchanged, why)."""
    head_end = c.index('<itemlayout')
    head = c[:head_end]
    g = dict((k, int(v)) for k, v in GEOM.findall(head))
    if set(g) != {'left', 'top', 'width', 'height'}:
        return c, 'no plain geometry'
    want = counts(c, g['width'], g['height'])
    horiz = '<orientation>horizontal</orientation>' in head
    if c.startswith('<control type="panel"'):
        # a panel draws the rows above and below that fall inside its area: grown, it shows cut-off rows (user
        # 2026-12-09, Cards). Panels keep their size; their halos are drawn outside (outside()).
        return c, 'panel'
        ews = [e for e in range(px, 2 * px + 1) if counts(c, g['width'] + e, g['height']) == want]
        ehs = [e for e in range(py, 2 * py + 1) if counts(c, g['width'], g['height'] + e) == want]
        if not ews or not ehs:
            return c, 'page maths would change'
        ew, eh = max(ews), max(ehs)
    else:
        ew = px if horiz else 2 * px
        eh = 2 * py if horiz else py
    if counts(c, g['width'] + ew, g['height'] + eh) != want:
        return c, 'page maths would change'
    new = {'left': g['left'] - px, 'top': g['top'] - py, 'width': g['width'] + ew, 'height': g['height'] + eh}
    head = GEOM.sub(lambda m: '<%s>%d</%s>' % (m.group(1), new[m.group(1)], m.group(1)), head, count=4)
    i = head.index('>') + 1
    head = head[:i] + '<!--spotpad %d,%d,%d,%d-->' % (g['left'], g['top'], g['width'], g['height']) + head[i:]
    return head + c[head_end:], None


def outside(c, cid):
    """for a panel whose page is one row (its height is just under two rows, so Down scrolls and the focus stays on the
    top row; growing it would change that), the halo cannot live inside the panel: it would be clipped at the
    panel's top. One halo per column is drawn just before the panel instead, shown on Container(cid).Column(n); per
    layout variant (condition) its own set. Returns the controls and the layout bodies without their inside halo."""
    head = c[:c.index('<itemlayout')]
    g = dict((k, int(v)) for k, v in GEOM.findall(head))
    out, before = [], []
    for m in re.finditer(r'<focusedlayout width="(\d+)" height="(\d+)"([^>]*)>(.*?)</focusedlayout>', c, re.S):
        iw = int(m.group(1))
        cond = re.search(r'condition="([^"]*)"', m.group(3))
        body = re.sub(r'<!--spot-->.*?<!--/spot-->', '', m.group(4), flags=re.S)
        art = main_art(body)
        if not art:
            continue
        _s, _e, x, y, w, h, _mask, _vis = art
        off = re.match(r'\s*<control type="group">\s*<left>(-?\d+)</left>\s*<top>(-?\d+)</top>', body)
        ox, oy = (int(off.group(1)), int(off.group(2))) if off else (0, 0)
        zw, zh = int(round(w * 1.05)), int(round(h * 1.05))
        ax, ay = g['left'] + ox + x - (zw - w) // 2, g['top'] + oy + y - (zh - h) // 2 - LIFT
        ih = int(m.group(2))
        rows = -(-g['height'] // ih)                 # every row that shows, even in part (focus can reach it)
        for r in range(rows):
            for n in range(int(g['width'] / iw)):
                vis = 'Control.HasFocus(%d) + Container(%d).Row(%d) + Container(%d).Column(%d)' % (cid, cid, r, cid, n)
                if cond:
                    vis += ' + [%s]' % cond.group(1)
                for b in before:                 # Kodi takes the first layout whose condition holds
                    vis += ' + ![%s]' % b
                out.append('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
                           '<texture border="%d" colordiffuse="b3e8b04b">common/spot_glow.png</texture><visible>%s</visible>'
                           '<animation effect="fade" start="0" end="100" time="140">Visible</animation></control>'
                           % (ax + n * iw - GLOW, ay + r * ih - GLOW, zw + 2 * GLOW, zh + 2 * GLOW, BORDER, vis))
        if cond:
            before.append(cond.group(1))
    return '<!--spot-->' + ''.join(out) + '<!--/spot-->'


def run(undo):
    t = io.open(P, encoding='utf-8', newline='').read()
    t = re.sub(r'<!--spot-->.*?<!--/spot-->', '', t, flags=re.S)
    done, skipped = [], []
    for cid in VIEWS:
        pos = 0
        rx = re.compile(r'<control type="(?:panel|wraplist|fixedlist)" id="%d">' % cid)
        while True:
            m = rx.search(t, pos)
            if not m:
                break
            e = ctl_end(t, m.start())
            c = unpad(t[m.start():e])
            if not undo:
                px, py = PADS.get(cid, (PAD, PAD))
                c, why = pad(c, px, py)
                padded = why is None
                if why:
                    skipped.append((cid, why))

                def lay(x, padded=padded):
                    tag, body, close = x.group(1), x.group(2), x.group(3)
                    if tag.startswith('<focusedlayout'):
                        body, ok = focused(body, cid)
                        if ok and cid not in done:
                            done.append(cid)
                    else:
                        body = item(body, cid)
                    if padded:
                        body = ('<!--spot--><control type="group"><left>%d</left><top>%d</top><!--/spot-->' % (px, py)
                                + body + '<!--spot--></control><!--/spot-->')
                    return tag + body + close
                c = re.sub(r'(<(?:focusedlayout|itemlayout)[^>]*>)(.*?)(</(?:focusedlayout|itemlayout)>)', lay, c, flags=re.S)
                if why in ('page maths would change', 'panel'):
                    c = re.sub(r'<!--spot--><control type="image">(?:(?!<!--/spot-->).)*?spot_glow.png.*?<!--/spot-->', '', c,
                               flags=re.S)
                    c = outside(c, cid) + c
            t = t[:m.start()] + c + t[e:]
            pos = m.start() + len(c)
    if not undo:
        assets()
    io.open(P, 'w', encoding='utf-8', newline='').write(t)
    print('spotlight views:', done, 'not padded:', skipped)


if __name__ == '__main__':
    run('--undo' in sys.argv)
