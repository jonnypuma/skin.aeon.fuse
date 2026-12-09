# -*- coding: utf-8 -*-
"""0.58.2 page build: the Fused Glass library views build in order when the window opens (user 2026-12-09, motion
mockup idea 3: "grids - ok" (rows rise), "list views: panels/artwork on the left of the screen slides in from the
left, panels/artwork on the right side of the screen slide in from the right", "coverflows and flix - ok ... they also
have info panels which needs animations").

Every piece of a view (the direct children of the FG_V<id>_View group) builds in, once the list has loaded, by where
it is:
  - the tiles of an artwork view (panel / wraplist / fixedlist with an icon viewtype) and their halos: rise 60 px;
  - a wide panel low on the screen (the item-in-focus card under a grid): rises after the tiles;
  - anything else: slides in from its own side (centre left of 960: from the left, else from the right);
  - left alone: full-screen backgrounds, the header line, the A-Z rail (chrome stays put).
No animation with Reduce motion. The shimmer placeholders live inside the item layouts, so they rise with their tiles.
Kodi cannot stagger the rows inside one container: a grid's rows rise together. Run after spotlight_0582.py (which
rebuilds the halo controls), before press_0582.py. Repeatable; --undo removes it."""
import io
import os
import re
import sys

SKIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(SKIN, '1080i', 'Includes_Fused.xml')
ART = re.compile(r'<control type="(?:panel|wraplist|fixedlist)" id="(\d+)">')
COND = '!Skin.HasSetting(aeon.reducemotion)'


HOLD = 700          # ms the pieces wait, unseen, before building: the first moment after a library window opens is
                    # spent loading art (frames drop and a build there is over before it shows; Container.IsUpdating
                    # stays false for the movie list: Kodi fills it before the window shows)


SLOW = float(os.environ.get('PB_SLOW', '1'))   # test only: PB_SLOW=5 for a slow-motion copy the box screenshots can catch


def anim(dx, dy, delay):
    """WindowOpen with a hold: the pieces sit at their start (unseen) for HOLD ms, then build. A Conditional animation
    does not work here: Kodi sets one whose condition is already true at window load straight to its end state."""
    d = int((delay + HOLD) * SLOW)
    return ('<animation type="WindowOpen" condition="%s"><!--pb--><effect type="slide" start="%d,%d" end="0,0" time="%d" '
            'delay="%d" tween="cubic" easing="out"/><effect type="fade" start="0" end="100" time="%d" delay="%d"/>'
            '</animation>' % (COND, dx, dy, int(900 * SLOW), d, int(650 * SLOW), d))


def ctl_end(t, i):
    d = 0
    for m in re.finditer(r'<control\b|</control>', t[i:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return i + m.end()


def children(t, g0, g1):
    """(start, end) of the direct child controls of the group spanning t[g0:g1]"""
    out, i = [], t.index('>', g0) + 1
    while True:
        m = re.compile(r'<control\b').search(t, i, g1)
        if not m:
            return out
        e = ctl_end(t, m.start())
        if e is None or e > g1:
            return out
        out.append((m.start(), e))
        i = e


def num(x, tag):
    m = re.search(r'<%s>(-?\d+)</%s>' % (tag, tag), x)
    return int(m.group(1)) if m else None


def is_art(c):
    m = ART.match(c)
    if not m:
        return False
    v = re.search(r'<viewtype[^>]*>(\w+)', c[:c.find('<itemlayout')])
    return bool(v and v.group(1) in ('icon', 'wrap', 'wide', 'biginfo'))


def card_top(t, parts):
    """the top of the wide card low on the screen (the item in focus under a grid), or None"""
    tops = [num(t[s:e], 'top') for s, e in parts
            if (num(t[s:e], 'width') or 0) >= 1400 and (num(t[s:e], 'top') or 0) >= 300 and (num(t[s:e], 'height') or 0) < 900]
    return min(tops) if tops else None


def kind(c, card):
    """the animation for one child, or None; what lies on the card moves with it"""
    if 'spot_glow.png' in c[:400] or (is_art(c)):
        return anim(0, 160, 150)
    x, w, y, h = num(c, 'left'), num(c, 'width'), num(c, 'top'), num(c, 'height')
    if c.startswith('<control type="image">') and ('scrim' in c or 'videowindow' in c):   # shading stays put
        return None
    if card is not None and y is not None and y >= card - 8 and (x is None or x < 1800):
        return anim(0, 160, 450)
    if x is None:
        x = 0
    if w is None:
        w = 1920 - x
    if y is not None and y < 80 and (h or 0) <= 40:             # header line
        return None
    if x >= 1800 and w <= 120:                                  # the A-Z rail
        return None
    if w >= 1400:
        if y is not None and y >= 300 and (h or 0) < 900:      # the item-in-focus card under the tiles
            return anim(0, 160, 450)
        return None                                             # backgrounds, scrims
    return anim(-240, 0, 0) if x + w / 2 < 960 else anim(240, 0, 300)


def run(undo):
    t = io.open(P, encoding='utf-8', newline='').read()
    t = re.sub(r'<animation type="(?:WindowOpen|Conditional)" condition="[^"]*"(?: reversible="false")?><!--pb-->.*?</animation>',
               '', t, flags=re.S)
    t = t.replace('<control type="group"><!--pbw-->', '').replace('</control><!--/pbw-->', '')
    n = 0
    if not undo:
        for inc in list(re.finditer(r'<include name="FG_V(\d+)_View">', t))[::-1]:
            g0 = t.index('<control type="group">', inc.end())
            g1 = ctl_end(t, g0)
            parts = children(t, g0, g1)
            card = card_top(t, parts)
            for s, e in parts[::-1]:
                c = t[s:e]
                a = kind(c, card)
                if not a:
                    continue
                # the animation goes on a wrapper group, never on the piece itself: Kodi does not give focus to a
                # list that is waiting out an animation delay (the List view opened without focus)
                t = t[:s] + '<control type="group"><!--pbw-->' + a + t[s:e] + '</control><!--/pbw-->' + t[e:]
                n += 1
    io.open(P, 'w', encoding='utf-8', newline='').write(t)
    print('page build animations:', n)


if __name__ == '__main__':
    run('--undo' in sys.argv)
