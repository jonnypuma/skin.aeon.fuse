"""0.57.1 showcasew: Fused Glass Showcase (523) info card - the status line ("Unwatched", subtitles, chapters,
commentary) and the media chips under it were grouplists 1452 wide, so a long line ran into the plot (x 716; box shot
2026-12-05: COMMENTARY over the plot). They now end at the left column's edge (120 + 572 = 692); what does not fit is
left out by the grouplist instead of drawn over the plot. Run after the library generators. Repeatable."""
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
s = open(F, encoding='utf-8').read()
a = s.index('<include name="FG_V523_View">')
b = s.index('\n\t</include>', a)
t = s[a:b]
n = 0
for top in ('942', '978'):
    for h in ('32', '36'):
        o = '<control type="grouplist"><left>120</left><top>%s</top><width>1452</width><height>%s</height>' % (top, h)
        n += t.count(o)
        t = t.replace(o, o.replace('<width>1452</width>', '<width>572</width>'))
s = s[:a] + t + s[b:]
open(F, 'w', encoding='utf-8', newline='').write(s)
print('grouplists narrowed', n)
