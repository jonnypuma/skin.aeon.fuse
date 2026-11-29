# -*- coding: utf-8 -*-
"""0.56.59 fontpick: the font picker (script-aeon-fonts.xml), two canvas notes (board 14, 2026-11-28).
1. Aeon Glass: "focus bar is not in frosted glass style". The preview mock-up (Aeon_FontMock) drew its sample focused
   row as Aeon's white bar with dark ink; Aeon Glass's focus is the frosted row (aeon_row_glass in the accent) with
   white ink, so the mock-up now shows that in Aeon Glass (Aeon keeps the white bar).
2. Fusion: "the outline is clipping and missing on the top and left". The focused card's ring is drawn 3 px outside
   the card and the panel clips its items to its own box; the cards now sit 4 px inside the panel (the panel 4 px
   out), so the ring is whole and the cards stay where they were. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = '0.56.59 fontpick'
AG = '$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]'


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, s):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='').write(s)


# 1. the mock-up's focused row
s = rd('Includes_Aeon_Menu.xml')
a = s.index('<include name="Aeon_FontMock">')
b = s.index('\n\t</include>', a)
blk = s[a:b]
if MARK not in blk:
    old = ('<control type="image"><left>40</left><top>162</top><width>920</width><height>88</height><texture colordiffuse="aeon_white">'
           'common/white.png</texture><visible>!$EXP[Aeon_FGlass]</visible></control>')
    assert blk.count(old) == 1
    blk = blk.replace(old, old.replace('<visible>!$EXP[Aeon_FGlass]</visible>', '<visible>!$EXP[Aeon_VGlass]</visible>') +
                      '<control type="image"><left>40</left><top>162</top><width>920</width><height>88</height><texture border="4,0,0,0" '
                      'colordiffuse="aeon_accent">common/aeon_row_glass.png</texture><visible>%s</visible></control><!-- %s -->' % (AG, MARK))
    # the ink on that row: white on the frosted row
    i = blk.index(MARK)
    j = blk.index('<control type="image"><left>796</left><top>276</top>', i)
    seg = blk[i:j].replace('<textcolor>aeon_onbar</textcolor>', '<textcolor>$VAR[FontMock_Ink]</textcolor>')
    seg = seg.replace('colordiffuse="ff14171c">common/aeon_outline_sq.png', 'colordiffuse="$VAR[FontMock_Edge]">common/aeon_outline_sq.png')
    blk = blk[:i] + seg + blk[j:]
    s = s[:a] + blk + s[b:]
    v = ('\t<!-- %s -->\n\t<variable name="FontMock_Ink"><value condition="%s">ffffffff</value><value>aeon_onbar</value></variable>\n'
         '\t<variable name="FontMock_Edge"><value condition="%s">ccffffff</value><value>ff14171c</value></variable>\n' % (MARK, AG, AG))
    s = s[:a] + v + '\t' + s[a:] if not s[:a].endswith('\t') else s[:a - 1] + v + '\t' + s[a:]
    wr('Includes_Aeon_Menu.xml', s)

# 2. Fusion: room for the focus ring
s = rd('Includes_FGSWin.xml')
a = s.index('<include name="FontPick_PageFGS">')
old = '<control type="panel" id="100"><left>132</left><top>206</top><width>1668</width><height>744</height>'
if old in s[a:]:
    p = s.index(old, a)
    s = s[:p] + '<!-- %s -->' % MARK + '<control type="panel" id="100"><left>128</left><top>202</top><width>1672</width><height>748</height>' + s[p + len(old):]
    for tag in ('itemlayout', 'focusedlayout'):
        i = s.index('<%s width="556" height="372">' % tag, p)
        j = s.index('</%s>' % tag, i)
        open_tag = '<%s width="556" height="372">' % tag
        inner = s[i + len(open_tag):j]
        s = s[:i] + open_tag + '<control type="group"><left>4</left><top>4</top>' + inner + '</control>' + s[j:]
    wr('Includes_FGSWin.xml', s)
print('ok')
