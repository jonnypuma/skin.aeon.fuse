# -*- coding: utf-8 -*-
"""0.58.2 shimmer placeholders (user 2026-12-09: "implement: Shimmer placeholders while rows load", then "don't change
how rows load, just replace loading spinner where applicable").

Where a ROW of items loads, the spinner + "Loading" capsule is replaced by faint placeholder cards in the shape of the
row's own cards, each with a soft light band sweeping across it (left to right, card after card). Loading itself is
untouched. Home strip: only after Down on a section whose row is still loading (aeon.stripwait = that section, set by
the Down that starts the helper's wait, cleared when the row takes the focus or Home loads; user: "it should not show
unless user presses down"). Planner: the old capsule's visibility. Places:
  - Home strip (Aeon_H_StripLoading): 5 cards at the strip's spot, poster / square / landscape like the strip's tiles;
  - Planner day view (Custom_1168_Planner.xml): 4 rows of 1720 x 104;
  - Planner week view (Includes_Fused.xml, 7 columns 9511-9517): 3 cards of 200 x 100 per column.
Spinners that are not rows stay (busy dialog, progress toasts, Pictures "walking the sources").

Card: fg/r16.png (r16) in Fused Glass themes, common/white.png (hard edges) in Aeon themes. The band
(common/shimmer_band.png) never leaves the card: Kodi clips neither grouplists nor lists around a sliding child, so it
fades in, slides and fades out between the 16 px corner zones (Fused Glass) or the card edges (Aeon). Reduce motion: no band.
Idempotent: the replaced blocks carry <!-- shimmer_0582 --> markers and are rebuilt on every run."""
import io
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.dirname(HERE)
X = os.path.join(SKIN, '1080i')
MARK = 'shimmer_0582'
BAND = 200          # band width
R = 16              # Fused Glass corner radius (fg/r16.png)


def band_png():
    import math
    w, h = 200, 4
    im = Image.new('RGBA', (w, h))
    for x in range(w):
        a = int(round(255 * math.sin(math.pi * x / (w - 1)) ** 2))
        for y in range(h):
            im.putpixel((x, y), (255, 255, 255, a))
    im.save(os.path.join(SKIN, 'media', 'common', 'shimmer_band.png'))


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


def card(x, y, w, h, delay, base='1cffffff', glow_fg='2effffff', glow_ae='24ffffff', fg_only=False):
    """one placeholder card at x, y (relative to the enclosing group)"""
    out = ['<control type="group"><left>%d</left><top>%d</top>' % (x, y)]
    out.append('<control type="image"><width>%d</width><height>%d</height><texture border="%d" colordiffuse="%s">'
               'fg/r16.png</texture>%s</control>' % (w, h, R, base, '' if fg_only else '<visible>$EXP[Aeon_FGlass]</visible>'))
    if not fg_only:
        out.append('<control type="image"><width>%d</width><height>%d</height><texture colordiffuse="%s">common/white.png'
                   '</texture><visible>!$EXP[Aeon_FGlass]</visible></control>' % (w, h, base))
    for inset, glow, vis in ((R, glow_fg, '$EXP[Aeon_FGlass]'), (0, glow_ae, '!$EXP[Aeon_FGlass]')):
        if fg_only and inset == 0:
            continue
        # Kodi clips neither a grouplist nor a list around a sliding child (box test 2026-12-09), so the band stays
        # inside the card (sweep())
        cond = '!Skin.HasSetting(aeon.reducemotion)' + ('' if fg_only else ' + ' + vis)
        out.append(sweep(w - 2 * inset, h, glow, cond, delay, inset))
    out.append('</control>')
    return ''.join(out)


def strip_cards():
    """Home strip: list left 660, top 751, tile group +14,+14, pitch 257 (Aeon_H_Strip / Aeon_H_StripTile)"""
    gx, gy = 352, 764               # the capsule group's own position (kept, so the Low menu slide still applies)
    land = ('[String.IsEqual(Window(Home).Property(aeon.stripart),landscape) | '
            'String.IsEqual(Window(Home).Property(aeon.stripart),thumb)]')
    square = ('[String.IsEqual(Window(Home).Property(aeon.stripart),square) | [$EXP[Aeon_H_Music] + '
              '[String.IsEmpty(Window(Home).Property(aeon.stripart)) | String.IsEqual(Window(Home).Property(aeon.stripart),auto)]]]')
    kinds = (('!%s + !%s' % (land, square), 674 + 21, 765, 195, 292),
             (land, 674, 765 + 98, 237, 133),
             ('!%s + %s' % (land, square), 674, 765 + 46, 237, 237))
    out = []
    for cond, x0, y0, w, h in kinds:
        out.append('<control type="group"><visible>%s</visible>' % cond)
        for i in range(5):
            out.append(card(x0 + 257 * i - gx, y0 - gy, w, h, 120 * i))
        out.append('</control>')
    return ''.join(out)


def replace_block(text, start_pat, end_pat, new, label):
    """replace from the match of start_pat up to (not incl.) end_pat, or an earlier shimmer block"""
    m = re.search(start_pat, text, re.S)
    if not m:
        raise SystemExit('not found: ' + label)
    e = text.index(end_pat, m.end())
    return text[:m.end()] + new + text[e:]


def main():
    band_png()
    # 1. Home strip
    p = os.path.join(X, 'Includes_Aeon_Home.xml')
    t = io.open(p, encoding='utf-8', newline='').read()
    start = (r'<include name="Aeon_H_StripLoading">\s*<control type="group">\s*<left>352</left><top>764</top>\s*'
             r'<visible>[^\n]*</visible>\s*<animation type="Visible">[^\n]*</animation>\s*<animation type="Hidden">[^\n]*</animation>')
    t = replace_block(t, start, '\t\t</control>\n\t</include>' if '\r\n' not in t else '\t\t</control>\r\n\t</include>',
                      '\n\t\t\t<!-- %s: placeholder cards in the strip\'s shape instead of the spinner capsule -->%s\n'
                      % (MARK, strip_cards()), 'home strip')
    # 1b. only after Down (user 2026-12-09: "it should only show if user presses down"): Down on a loading section sets
    #     aeon.stripwait = its section; the placeholders need it to match the focused section; the strip taking the
    #     focus and Home loading clear it. Loading itself is untouched.
    WAIT = ' + String.IsEqual(Window(Home).Property(aeon.stripwait),Container(9000).ListItem.Label2)'
    vis = '<visible>Control.HasFocus(9000) + $EXP[Aeon_H_StripLoad]'
    # also while the row itself has the focus and reloads (a submenu switch, e.g. Music > Recently played: the row is
    # hidden until its new list is in; user 2026-12-09)
    # with the row focused, only while the row itself is slid away (Aeon_H_Strip's own rule): the submenu list
    # refreshing alone left the row's art on screen under the placeholders (user 2026-12-10, TV > In progress shows)
    own = ' | '.join('[Control.HasFocus({i}) + Container({i}).IsUpdating + [!Integer.IsGreater(Container({i}).NumItems,0) | '
                     '!String.IsEqual(Window(Home).Property(aeon.subsel.{s}),Window(Home).Property(aeon.hq.sl.{s}))]]'
                     .format(i=i, s=s) for i, s in ((9301, 'movies'), (9302, 'tv'), (9303, 'music')))
    new_vis = ('<visible>[[Control.HasFocus(9000)%s + $EXP[Aeon_H_StripLoad]] | %s]</visible>' % (WAIT, own))
    if new_vis not in t:
        olds = [vis + WAIT + '</visible>', vis + '</visible>',
                ('<visible>[[Control.HasFocus(9000)%s] | Control.HasFocus(9301) | Control.HasFocus(9302) | '
                 'Control.HasFocus(9303)] + $EXP[Aeon_H_StripLoad]</visible>' % WAIT)]
        old = [o for o in olds if o in t]
        assert len(old) == 1 and t.count(old[0]) == 1
        t = t.replace(old[0], new_vis)
    for strip, sec in ((9301, 'movies'), (9302, 'tv'), (9303, 'music')):
        run = '>RunScript(script.aeon.helper,focusstrip,%d)</ondown>' % strip
        setp = '>SetProperty(aeon.stripwait,%s,home)</ondown>' % sec
        if setp not in t:
            i = t.index(run)
            s = t.rindex('<ondown', 0, i)
            line = t[s:i] + setp
            t = t[:s] + line + t[s:]
    onf = '<onfocus>ClearProperty(aeon.stripwait,home)</onfocus>'
    anchor = '<control type="fixedlist" id="$PARAM[id]">'
    if onf not in t:
        assert t.count(anchor) == 1
        t = t.replace(anchor, anchor + onf)
    io.open(p, 'w', encoding='utf-8', newline='').write(t)
    h = os.path.join(X, 'Home.xml')
    ht = io.open(h, encoding='utf-8', newline='').read()
    onl = '<onload>ClearProperty(aeon.stripwait,home)</onload>'
    if onl not in ht:
        a = '<onload>ClearProperty(aeon.splash.keep,home)</onload>'
        assert ht.count(a) == 1
        ht = ht.replace(a, a + onl)
        io.open(h, 'w', encoding='utf-8', newline='').write(ht)
    # 1c. each tile's own placeholder under its art (user 2026-12-09: Music Last played showed no placeholders, the album
    #     covers were invisible until loaded): a card in the tile's shape sits right under the art image and shows
    #     until the picture has loaded (art is opaque and covers it). Same focus zoom as the art. Not on the + tile.
    i0 = t.index('<include name="Aeon_H_StripTile">')
    i1 = t.index('\n\t</include>', i0)
    body = t[i0:i1]
    body = re.sub(r'<!-- shimmer_0582 tile -->.*?<!-- /shimmer_0582 tile -->\s*', '', body, flags=re.S)
    zoom = ('<animation type="Conditional" condition="$PARAM[focused] + Control.HasFocus($PARAM[id]) + '
            '!Skin.HasSetting(aeon.reducemotion)"><effect type="zoom" start="100" end="106" center="%s" time="200" '
            'tween="cubic" easing="out"/></animation>')
    shapes = (('$VAR[Aeon_H_StripArt]<', '!$EXP[Aeon_TileS] + !$EXP[Aeon_TileL]', 21, 0, 195, 292, '118,146'),
              ('$VAR[Aeon_H_StripArtSq]<', '$EXP[Aeon_TileS]', 0, 46, 237, 237, '118,165'),
              ('$VAR[Aeon_H_TileArtL]<', '$EXP[Aeon_TileL]', 0, 98, 237, 133, '118,165'))
    for art, vis, x, y, w, h, ctr in shapes:
        a = body.index('<texture background="true">' + art)
        s = body.rindex('<control type="image">', 0, a)
        c = card(x, y, w, h, 0)
        c = c.replace('<control type="group">', '<control type="group">' + (zoom % ctr) +
                      '<visible>%s + !$EXP[Home_IsMoreItem]</visible>' % vis, 1)
        body = body[:s] + '<!-- shimmer_0582 tile -->' + c + '<!-- /shimmer_0582 tile -->' + body[s:]
    t = t[:i0] + body + t[i1:]
    io.open(p, 'w', encoding='utf-8', newline='').write(t)
    # 2. Planner day view
    p = os.path.join(X, 'Custom_1168_Planner.xml')
    t = io.open(p, encoding='utf-8', newline='').read()
    start = (r'<control type="group">\s*<left>801</left><top>310</top>\s*<visible>\[String\.IsEqual\(Window\(Home\)\.Property\(aeon\.planner\.mode\),day\)[^\n]*</visible>\s*'
             r'<animation type="Visible">[^\n]*</animation>')
    rows = ''.join(card(85 - 801, 290 - 310 + 108 * k, 1720, 104, 140 * k) for k in range(4))
    t = replace_block(t, start, '</control>\n\t\t<!-- an empty day' if '\r\n' not in t else '</control>\r\n\t\t<!-- an empty day',
                      '\n\t\t\t<!-- %s: placeholder rows instead of the spinner capsule -->%s\n\t\t' % (MARK, rows), 'planner day')
    io.open(p, 'w', encoding='utf-8', newline='').write(t)
    # 3. Planner week columns (Fused Glass only)
    p = os.path.join(X, 'Includes_Fused.xml')
    t = io.open(p, encoding='utf-8', newline='').read()
    n = 0
    for c in range(1, 8):
        lst = 9510 + c
        start = (r'<control type="group"><left>20</left><top>58</top>\s*<visible>\[Container\(%d\)\.IsUpdating[^\n]*</visible>\s*'
                 r'<animation type="Visible">[^\n]*</animation>' % lst)
        cards = ''.join(card(15 - 20, 62 - 58 + 112 * k, 200, 100, 140 * k + 60 * (c - 1), base='1fffffff', fg_only=True)
                        for k in range(3))
        m = re.search(start, t, re.S)
        if not m:
            raise SystemExit('not found: week column %d' % c)
        e = t.index('</control>\n\t\t\t\t<control type="list" id="%d">' % lst if '\r\n' not in t else
                    '</control>\r\n\t\t\t\t<control type="list" id="%d">' % lst, m.end())
        nl = '\r\n' if '\r\n' in t else '\n'
        t = t[:m.end()] + nl + '\t\t\t\t\t<!-- %s: placeholder cards instead of the spinner -->%s%s\t\t\t\t' % (MARK, cards, nl) + t[e:]
        n += 1
    io.open(p, 'w', encoding='utf-8', newline='').write(t)
    print('home strip, planner day, %d week columns' % n)


if __name__ == '__main__':
    main()
