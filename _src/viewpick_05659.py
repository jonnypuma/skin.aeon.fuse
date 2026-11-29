# -*- coding: utf-8 -*-
"""0.56.59 viewpick: one view picker. The classic library header's View pills (video 9326 / 9327, music 9326) opened
the old picker 1161 (make_library_panel, its views 500-509 are gone from the windows' <views>), the Library panel and
every other look open 1164 (music) / 1165 (video). The pills now open 1164 / 1165 too and 1161 is removed (its file,
its place in the frost list). The user, 2026-11-29: "Yes, build both". Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, s):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='').write(s)


for f, new in (('Includes_Views_Video.xml', 'ActivateWindow(1165)'), ('Includes_Views_Music.xml', 'ActivateWindow(1164)')):
    s = rd(f)
    t = s.replace('<onclick>ActivateWindow(1161)</onclick>', '<onclick>%s</onclick>' % new)
    if t != s:
        wr(f, t)
s = rd('Includes_Fused.xml')
t = s.replace(' | Window.IsVisible(1161)]', ']')
if t != s:
    wr('Includes_Fused.xml', t)
p = os.path.join(D, 'Custom_1161_ViewPicker.xml')
if os.path.exists(p):
    os.remove(p)
s = rd('Includes_LibraryPanel.xml')
print('left:', [n for n in os.listdir(D) if n.endswith('.xml') and '1161' in rd(n).replace('31161', '')])
