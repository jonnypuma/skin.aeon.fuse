# -*- coding: utf-8 -*-
"""0.56.56 Fusion Pictures, view 519 "Photos" (user's canvas note on Fusion Pictures: "needs to be redone in Fused Glass
style, hard edges, button style etc." - the Fused Glass style is Fusion now): Fusion drew it as Fused Glass. Fusion
keeps the rounded artwork (photo panel, thumbnails) and draws the rest hard-edged: the list card and the bottom band
become Fusion's 1 px frame lines (FGS_LineFrame), the focused row a square bar edge to edge. Fused Glass unchanged.
Run after _src/picsaeon_05656.py. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Aeon_Pics.xml')
MARK = '<!-- 0.56.56 picfgs -->'


def body(b):
    if MARK in b:
        return b
    # the list card
    old = '<control type="group"><left>90</left><top>196</top><width>1000</width><height>768</height><include>AG_Card_L</include></control>'
    new = ('<control type="group"><left>90</left><top>196</top><width>1000</width><height>768</height><include condition="!$EXP[FGS]">AG_Card_L</include>'
           '<include content="FGS_LineFrame" condition="$EXP[FGS]"><param name="w" value="1000"/><param name="h" value="768"/></include></control>' + MARK)
    if old not in b:
        raise SystemExit('picfgs: card anchor')
    b = b.replace(old, new, 1)
    # the focused row: Fused Glass's inset rounded bar outside Fusion, a square bar edge to edge in Fusion
    fr = '<visible>Control.HasFocus(519) + $EXP[Aeon_FGlass]</visible></control>'
    k = b.index(fr)
    b = (b[:k] + '<visible>Control.HasFocus(519) + $EXP[Aeon_FGlass] + !$EXP[FGS]</visible></control>'
         '<control type="image"><left>0</left><top>4</top><width>1000</width><height>56</height><texture colordiffuse="$VAR[AG_Accent_L]">common/white.png</texture>'
         '<visible>Control.HasFocus(519) + $EXP[FGS]</visible></control>' + b[k + len(fr):])
    # the band: rounded frost + edge outside Fusion, frame lines in Fusion
    for tex in ('fg/r24.png', 'fg/e24.png'):
        pat = re.compile(r'(<control type="image"><left>90</left><top>980</top><width>1710</width><height>88</height><texture border="24" colordiffuse="[^"]+">%s</texture><visible>)\$EXP\[Aeon_FGlass\](</visible></control>)' % re.escape(tex))
        b, n = pat.subn(r'\1$EXP[Aeon_FGlass] + !$EXP[FGS]\2', b, 1)
        if n != 1:
            raise SystemExit('picfgs: band ' + tex)
    b = b.replace('<!-- the band: the folder, its items, the hint, the sort -->',
                  '<!-- the band: the folder, its items, the hint, the sort -->'
                  '<control type="group"><left>90</left><top>980</top><visible>$EXP[FGS]</visible><include content="FGS_LineFrame"><param name="w" value="1710"/><param name="h" value="88"/></include></control>', 1)
    return b


def main():
    s = io.open(P, encoding='utf-8').read()
    i = s.index('<include name="Aeon_519_FG">')
    j = s.index('\n\t</include>', i)
    t = s[:i] + body(s[i:j]) + s[j:]
    if t != s:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
        print('picfgs: Includes_Aeon_Pics.xml')


if __name__ == '__main__':
    main()
