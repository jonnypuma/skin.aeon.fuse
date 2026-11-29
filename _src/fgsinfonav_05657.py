# -*- coding: utf-8 -*-
"""0.56.57 Fusion information page (VidInfo_PageFGS) navigation (user: "on tv show information screen, not allowed to
navigate to 'More'. fix all navigation on the item navigation screens"; box probe: Left / Right did nothing in the
button row on the film and the show page, and Up was stuck in Recommended / Similar / Reviews).
1. Button row (grouplist 9000: Resume, Play, From start, Browse, Trailer, Versions, Extras, More): each button sits in a
   group of its own (its focus shadow, the group carries the button's condition) and Kodi does not hand Left / Right on
   between buttons nested in groups, so the focus stayed on the first one. Every button gets explicit Left / Right to
   the nearest neighbour that is visible AND enabled (Kodi disables Versions / Extras when a film has none).
2. Sections: Cast (50), Recommended (9301) and Similar (9302) hide while a section below has focus (the page slides
   up); Kodi cannot move the focus to a hidden control, so Up was stuck. Their visibility allows hidden focus now, and so
   does the top area's (plot button 9001 and the button row hide while a section has focus: Up from Cast was stuck).
Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_VideoInfo.xml')
A = '<!-- 0.56.53 fgs video info: begin -->'
B = '<!-- 0.56.53 fgs video info: end -->'
MARK = '<!-- 0.56.57 fgsinfonav -->'
ROW = ['9', '8', '9013', '9012', '9016', '14', '15', '9010']


def chain(ids, me, direction):
    """conditional moves from `me` to the nearest visible id in `ids` order (direction +1 right, -1 left)"""
    k = ids.index(me)
    seq = ids[k + 1:] if direction > 0 else list(reversed(ids[:k]))
    tag = 'onright' if direction > 0 else 'onleft'
    out, skip = [], []
    for nid in seq:
        cond = ' + '.join(['![Control.IsVisible(%s) + Control.IsEnabled(%s)]' % (x, x) for x in skip] + ['Control.IsVisible(%s) + Control.IsEnabled(%s)' % (nid, nid)])
        out.append('<%s condition="%s">%s</%s>' % (tag, cond, nid, tag))
        skip.append(nid)
    if not out:
        out.append('<%s>noop</%s>' % (tag, tag))
    return ''.join(out)


def fix(b):
    k = b.index('<control type="grouplist" id="9000"')
    e = b.index('<control type="grouplist" id="9100"')
    g = b[k:e]
    for bid in ROW:
        bt = re.search(r'<control type="button" id="%s">(.*?)</control>' % bid, g, re.S)
        if not bt:
            raise SystemExit('fgsinfonav: button %s' % bid)
        bt = re.search(r'<control type="button" id="%s">(.*?)</control>' % bid, g, re.S)
        body = bt.group(1)
        body = re.sub(r'<on(?:left|right)(?: condition="[^"]*")?>[^<]*</on(?:left|right)>', '', body)
        body = body.replace('<onup>', chain(ROW, bid, -1) + chain(ROW, bid, +1) + '<onup>', 1)
        g = g[:bt.start(1)] + body + g[bt.end(1):]
    b = b[:k] + g + b[e:]
    for lid, vis in (('50', '![Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)]'),
                     ('9301', '![Control.HasFocus(9302) | Control.HasFocus(9303)]'),
                     ('9302', '!Control.HasFocus(9303)')):
        tag = '<control type="list" id="%s">' % lid
        i = b.index(tag)
        old = '<visible>%s</visible>' % vis
        j = b.index(old, i)
        if j - i > 3000:
            raise SystemExit('fgsinfonav: list %s visibility' % lid)
        b = b[:j] + '<visible allowhiddenfocus="true">%s</visible>' % vis + b[j + len(old):]
    top = '<visible>![Control.HasFocus(50) | Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)]</visible>'
    for cid in ('9001', '9000'):
        k = b.index('id="%s"' % cid)
        done = top.replace('<visible>', '<visible allowhiddenfocus="true">', 1)
        g = b.rfind(top, 0, k)
        if g < 0 or b.rfind(done, 0, k) > g:     # (9001 and 9000 share the group: fixed already)
            if b.rfind(done, 0, k) < 0:
                raise SystemExit('fgsinfonav: top group of %s' % cid)
            continue
        b = b[:g] + done + b[g + len(top):]
    return b.replace(A, A + MARK, 1)


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index(A)
    j = s.index(B, i)
    s = s[:i] + fix(s[i:j]) + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgsinfonav: Includes_VideoInfo.xml')


if __name__ == '__main__':
    main()
