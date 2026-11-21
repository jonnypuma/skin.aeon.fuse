# -*- coding: utf-8 -*-
"""0.56.56 Aeon / Aeon Glass player information (FullInfo_Classic; user's canvas notes on both: "discart"): the film's
disc art sits behind the poster and peeks out above it (the free space over the poster's top), turning slowly while
the video plays. Only when the item has a discart (Player.Art(discart)); the text column (x 300) stays clear.
Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FusedPlayer.xml')
ANCHOR = '\t\t\t<!-- poster: the season\'s, the show\'s when the season has none, else the film\'s -->\n'
DISC = ('\t\t\t<!-- 0.56.56 osddisc: the disc behind the poster, peeking out above it -->\n'
        '\t\t\t<control type="image"><left>70</left><top>500</top><width>180</width><height>180</height><aspectratio>keep</aspectratio>'
        '<fadetime>300</fadetime><texture background="true">$INFO[Player.Art(discart)]</texture>'
        '<animation effect="rotate" end="-360" center="auto" time="24000" loop="true" reversible="false" condition="Player.Playing">Conditional</animation>'
        '<visible>!$EXP[Aeon_FGlass] + !String.IsEmpty(Player.Art(discart))</visible></control>\n')


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'osddisc' in s:
        return
    i = s.index('<include name="FullInfo_Classic">')
    k = s.index(ANCHOR, i)
    s = s[:k] + DISC + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('osddisc: Includes_FusedPlayer.xml')


if __name__ == '__main__':
    main()
