# -*- coding: utf-8 -*-
"""0.58.8 The focused film of a set (9441, Home): its chip row may run to 1800 like the other spotlight rows (the version
chip was cut off at 1420), and with the sidecar's second chip line the rows and the plot go 34 up, so the plot's second
line no longer lies behind the posters (they start at 432). Repeatable; run from the skin folder."""
import io

P = '1080i/Includes_Aeon_Home.xml'
t = io.open(P, encoding='utf-8', newline='').read()
M = '<!-- 0.58.8 setrow -->'
if M not in t:
    i = t.index('<!-- the film in focus in the strip: ratings, certificate')
    j = t.index('$INFO[Container(9441).ListItem.Plot]', i)
    part = t[i:j]
    w = '<left>120</left><top>306</top><width>1300</width>'
    assert part.count(w) == 2
    part = part.replace(w, '<left>120</left><top>306</top><width>1680</width>')
    a = '<visible>Control.HasFocus(9441)</visible>\n'
    assert part.count(a) == 1
    part = part.replace(a, a + '\t\t\t\t' + M + '<animation effect="slide" end="0,-34" time="0" condition="Skin.HasSetting(aeon.mi.sidecar) + '
                        'String.IsEqual(Window(Home).Property(aeon.mi.path),Container(9441).ListItem.FileNameAndPath)">Conditional</animation>\n')
    io.open(P, 'w', encoding='utf-8', newline='').write(t[:i] + part + t[j:])
