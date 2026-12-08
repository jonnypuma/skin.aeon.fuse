"""0.57.1: Fused Glass style OSD audio / subtitle track cards (lists 9310, 9311): the focus ring is drawn 3 px outside
the card and the list clipped it at its top and left edge (user, 2026-12-06: "the selection outline is clipping at the
top"). The list grows 3 px on every side, the cards move 3 px in, so nothing on screen moves and the ring fits."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
t = open(F, encoding='utf-8').read()
n = 0
for lid in ('9310', '9311'):
    head = '<control type="list" id="%s"><left>1065</left><top>456</top><width>735</width><height>80</height>' % lid
    if head not in t:
        print(lid, 'already done or not found')
        continue
    i = t.index(head)
    e = t.index('</content></control>', i)
    seg = t[i:e]
    body = seg[len(head):]
    a = body.index('<itemlayout')
    pre, lay = body[:a], body[a:]
    lay = lay.replace('<itemlayout width="242" height="80">', '<itemlayout width="242" height="86">')
    lay = lay.replace('<focusedlayout width="242" height="80">', '<focusedlayout width="242" height="86">')
    lay = re.sub(r'<left>(-?\d+)</left>', lambda m: '<left>%d</left>' % (int(m.group(1)) + 3), lay)
    lay = re.sub(r'<top>(-?\d+)</top>', lambda m: '<top>%d</top>' % (int(m.group(1)) + 3), lay)
    newhead = '<control type="list" id="%s"><left>1062</left><top>453</top><width>741</width><height>86</height>' % lid
    t = t[:i] + newhead + pre + lay + t[e:]
    n += 1
open(F, 'w', encoding='utf-8', newline='').write(t)
print('lists changed:', n)
