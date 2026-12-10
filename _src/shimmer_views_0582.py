# -*- coding: utf-8 -*-
"""0.58.2 shimmer placeholders in the library views (user 2026-12-09: "Yes, library views", after the Home rows).

Under every art image in a library view's item layouts (posters, thumbs, covers, banners, landscapes: the ones drawn
with aspectratio scale, so the picture fills its box and covers the placeholder once loaded) a placeholder card in the
same place and shape is drawn, with the soft light band of shimmer_0582.py sweeping across it. It shows only until the
picture has loaded. Copied from the art image: left/top/width/height, its <visible> and <animation> (focus zoom etc.).
Shape: the art's own diffuse mask (rounded Fused Glass masks) or a plain rectangle (Aeon). Left alone: aspectratio
keep (letterboxed art would show the card around it), icons, favourites, Home property art, the info pages (hands off).
When the item has none of the art its picture is made from (user 2026-12-09: a film without fanart, landscape and
clearlogo shimmered for ever in Cards), the band stops; on fanart cards "Artwork unavailable" (32925) shows instead; the
test per art variable is written as <expression name="SHV_Miss_<n>"> (every value of the variable empty or its
condition false). Reduce motion: no band. Idempotent: placeholders sit in <!--shv-->...<!--/shv--> and are rebuilt on every run;
--undo removes them."""
import io
import os
import re
import sys

X = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '1080i')
FILES = ('Includes_Fused.xml', 'Includes_Aeon_Views2.xml', 'Includes_Aeon_Views3.xml', 'Includes_Aeon_Video.xml',
         'Includes_Aeon_Sub.xml')
SKIP_TEX = ('ListItem.Icon', 'Aeon_FavArt', 'Window(Home).Property', 'logo', 'Logo', 'clearart', 'Clearart')
BAND = 200
INSET = 16
BASE = '1cffffff'
GLOW = '2effffff'

LAYOUT = re.compile(r'<(itemlayout|focusedlayout)\b.*?</\1>', re.S)
IMAGE = re.compile(r'<control type="image">(?:(?!<control\b)(?!</control>).)*?</control>', re.S)
OLD = re.compile(r'<!--shv-->.*?<!--/shv-->', re.S)


def sweep(inner, h, glow, cond, delay=0, left=0):
    """one smooth pass of the light band (user 2026-12-10: "the shimmer is not smooth at all"): the band is 45 % of the
    card's inner width (it was as wide as the card, so on Home it moved 1-5 px and only blinked), slides at one steady
    speed over 1.6 s and fades in and out with sine easing over 40 % of the pass each, then 0.6 s of rest"""
    band = max(24, int(inner * 0.45))
    travel = max(inner - band, 1)
    run, edge, rest = 1600, 640, 600
    return ('<control type="image"><left>%d</left><top>0</top><width>%d</width><height>%d</height>'
            '<texture colordiffuse="%s">common/shimmer_band.png</texture><visible>%s</visible>'
            '<animation type="Conditional" condition="true" loop="true" reversible="false">'
            '<effect type="slide" start="0,0" end="%d,0" time="%d" delay="%d"/>'
            '<effect type="fade" start="0" end="100" time="%d" delay="%d" tween="sine" easing="out"/>'
            '<effect type="fade" start="100" end="0" time="%d" delay="%d" tween="sine" easing="in"/>'
            '<effect type="fade" start="100" end="100" time="%d" delay="%d"/></animation></control>'
            % (left, band, h, glow, cond, travel, run, delay, edge, delay, edge, delay + run - edge, rest, delay + run))


def tag(b, name, default=None):
    m = re.search(r'<%s>\s*(-?\d+)\s*</%s>' % (name, name), b)
    return int(m.group(1)) if m else default


VARS = {}          # variable name -> body, from every 1080i file
MISS = {}          # texture text -> expression name


def load_vars():
    for f in os.listdir(X):
        if f.endswith('.xml'):
            s = io.open(os.path.join(X, f), encoding='utf-8').read()
            for m in re.finditer(r'<variable name="([^"]+)">(.*?)</variable>', s, re.S):
                VARS.setdefault(m.group(1), m.group(2))


def miss_cond(tex):
    """a condition true when the texture text gives an empty path, or None when it cannot be told"""
    m = re.fullmatch(r'\$INFO\[([^\],]+)\]', tex.strip())
    if m:
        return 'String.IsEmpty(%s)' % m.group(1)
    m = re.fullmatch(r'\$VAR\[([^\]]+)\]', tex.strip())
    if not m or m.group(1) not in VARS:
        return None
    parts = []
    for v in re.finditer(r'<value(?: condition="([^"]*)")?>(.*?)</value>', VARS[m.group(1)], re.S):
        inner = miss_cond(v.group(2)) if v.group(2).strip() else 'true'
        if inner is None:
            return None
        parts.append('[!%s | %s]' % ('[' + v.group(1) + ']', inner) if v.group(1) else '[%s]' % inner)
        if not v.group(1):
            break
    return ' + '.join(parts) if parts else None


def uses_fanart(tex):
    """the text only on fanart cards (user 2026-12-09: "only show it when fanart is not available"); posters, thumbs
    and covers without art keep a plain card (no band, no text)"""
    m = re.fullmatch(r'\$VAR\[([^\]]+)\]', tex.strip())
    body = VARS.get(m.group(1), '') if m else tex
    return 'fanart' in body.lower()


def loaded(c):
    """Kodi fills a big list's art lazily (after a jump to film 5,200 the art was empty for several seconds, user
    2026-12-10 saw "Artwork unavailable" on every card); the item's thumb is set in the same fill, so an empty thumb
    means not filled yet, not no art"""
    m = re.search(r'(Container\(\d+\)\.)?ListItem\.', c)
    return '!String.IsEmpty(%sListItem.Art(thumb))' % (m.group(1) or '' if m else '')


def miss_name(tex):
    if tex not in MISS:
        c = miss_cond(tex)
        c = None if c is None else '%s + [%s]' % (loaded(c), c)
        MISS[tex] = None if c is None else ('SHV_Miss_%d' % (len([k for k in MISS.values() if k]) + 1), c)
    return MISS[tex]


def placeholder(b):
    tex = re.search(r'<texture([^>]*)>([^<]*)</texture>', b)
    if not tex or 'background="true"' not in tex.group(1):
        return None
    if any(s in tex.group(2) for s in SKIP_TEX):
        return None
    ar = re.search(r'<aspectratio[^>]*>\s*(\w+)', b)
    if not ar or ar.group(1) != 'scale':
        return None
    w, h = tag(b, 'width'), tag(b, 'height')
    if not w or not h or w < 60 or h < 40:
        return None
    left, top = tag(b, 'left', 0), tag(b, 'top', 0)
    vis = ''.join(re.findall(r'<visible>.*?</visible>', b, re.S))
    anims = ''.join(re.findall(r'<animation\b.*?</animation>', b, re.S))
    mask = re.search(r'\sdiffuse="([^"]+)"', tex.group(1))
    base_tex = mask.group(1) if mask else 'common/white.png'
    inset = INSET if mask else 0
    mn = miss_name(tex.group(2))
    nomiss = ' + !$EXP[%s]' % mn[0] if mn else ''
    label = ('<control type="label"><left>12</left><top>0</top><width>%d</width><height>%d</height><align>center</align>'
             '<aligny>center</aligny><font>lb_small_20_semibold</font><textcolor>a6ffffff</textcolor><label>$ADDON[skin.aeon.fuse 32925]'
             '</label><visible>$EXP[%s]</visible></control>' % (w - 24, h, mn[0])) if mn and w >= 140 and uses_fanart(tex.group(2)) else ''
    return ('<!--shv--><control type="group"><left>%d</left><top>%d</top>%s%s'
            '<control type="image"><width>%d</width><height>%d</height><texture colordiffuse="%s">%s</texture></control>'
            '%s%s'
            '</control><!--/shv-->'
            % (left, top, anims, vis, w, h, BASE, base_tex,
               sweep(w - 2 * inset, h, GLOW, '!Skin.HasSetting(aeon.reducemotion)' + nomiss, 0, inset), label))


EXPR = os.path.join(X, 'Includes_Fused.xml')
EXP_OLD = re.compile(r'\n?\t<expression name="SHV_Miss_\d+">.*?</expression><!--shvx-->')


def write_exprs(undo):
    t = io.open(EXPR, encoding='utf-8', newline='').read()
    t = EXP_OLD.sub('', t)
    if not undo:
        add = ''.join('\n\t<expression name="%s">%s</expression><!--shvx-->' % (n, c.replace('&', '&amp;'))
                      for n, c in [v for v in MISS.values() if v])
        i = t.index('<includes>') + len('<includes>')
        t = t[:i] + add + t[i:]
    io.open(EXPR, 'w', encoding='utf-8', newline='').write(t)


def run(undo=False):
    load_vars()
    total = 0
    for f in FILES:
        p = os.path.join(X, f)
        t = io.open(p, encoding='utf-8', newline='').read()
        t2 = OLD.sub('', t)
        n = 0
        if not undo:
            def lay(m):
                def img(mi):
                    nonlocal n
                    ph = placeholder(mi.group(0))
                    if ph is None:
                        return mi.group(0)
                    n += 1
                    return ph + mi.group(0)
                return IMAGE.sub(img, m.group(0))
            t2 = LAYOUT.sub(lay, t2)
        if t2 != t:
            io.open(p, 'w', encoding='utf-8', newline='').write(t2)
        print('%-28s %d placeholders' % (f, n))
        total += n
    write_exprs(undo)
    print('total', total, 'missing-art tests', len([v for v in MISS.values() if v]))


if __name__ == '__main__':
    run('--undo' in sys.argv)
