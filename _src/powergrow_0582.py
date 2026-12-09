# -*- coding: utf-8 -*-
"""0.58.2 Home > Power button row (grouplist 9342, buttons 93421-93428): the focused button grows (user 2026-12-09:
"add the expand on focus animation for the Power home menu submenu buttons"). Each button's 212 x 250 group zooms
100 -> 110 around its circle (centre 106,82) while its button has the focus, 200 ms cubic out; none with Reduce motion.
Idempotent (marker <!--pwgrow-->)."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '1080i', 'Includes_Fused.xml')
OPEN = re.compile(r'(<control type="group">\s*<width>212</width><height>250</height>\s*<visible>[^<]*</visible>)'
                  r'(?!<!--pwgrow-->)')
ANIM = ('<!--pwgrow--><animation type="Conditional" condition="Control.HasFocus(%d) + !Skin.HasSetting(aeon.reducemotion)" '
        'reversible="true"><effect type="zoom" start="100" end="110" center="106,82" time="200" tween="cubic" '
        'easing="out"/></animation>')


def main():
    t = io.open(P, encoding='utf-8', newline='').read()
    out, pos, n = [], 0, 0
    for m in OPEN.finditer(t):
        nxt = re.search(r'id="(9342[1-8])"', t[m.end():m.end() + 1500])
        if not nxt:
            continue
        out.append(t[pos:m.end()] + ANIM % int(nxt.group(1)))
        pos = m.end()
        n += 1
    out.append(t[pos:])
    t2 = ''.join(out)
    if t2 != t:
        io.open(P, 'w', encoding='utf-8', newline='').write(t2)
    print('power buttons grown:', n, '| total markers:', t2.count('<!--pwgrow-->'))


if __name__ == '__main__':
    main()
