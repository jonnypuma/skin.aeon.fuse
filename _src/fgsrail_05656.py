# -*- coding: utf-8 -*-
"""0.56.56 Fusion library views, the right rail (clock, letters, count; 22 copies, one per Fused library view at
1836,24 64x1032): Fused Glass's rounded frosted capsule (fg/r32 + fg/e32) in Fusion too. Fusion draws it square: the
same fill through common/white.png and 1 px frame lines (fg/fgs_frame66.png, a 66 px square with a 1 px edge, so the
border="32" slicing keeps the lines 1 px). Fused Glass unchanged. Part of the side strips note ("sidestrips have to be
made in Fusion style"). Repeatable."""
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '1080i', 'Includes_Fused.xml')
TEX = os.path.join(HERE, '..', 'media', 'fg', 'fgs_frame66.png')
MARK = '<!-- 0.56.56 fgsrail -->'
HEAD = '<control type="image"><left>1836</left><top>24</top><width>64</width><height>1032</height>'
FILL = HEAD + '<texture border="32" colordiffuse="$VAR[FG_Strip]">fg/r32.png</texture>'
EDGE = HEAD + '<texture border="32" colordiffuse="$VAR[FG_Edge]">fg/e32.png</texture>'
VARS = (MARK + '<variable name="FGS_RailFill"><value condition="$EXP[FGS]">common/white.png</value><value>fg/r32.png</value></variable>'
        '<variable name="FGS_RailEdge"><value condition="$EXP[FGS]">fg/fgs_frame66.png</value><value>fg/e32.png</value></variable>'
        '<variable name="FGS_RailEdgeCol"><value condition="$EXP[FGS]">24ffffff</value><value>$VAR[FG_Edge]</value></variable>\n\t')


def tex():
    if os.path.exists(TEX):
        return
    im = Image.new('RGBA', (66, 66), (255, 255, 255, 0))
    for k in range(66):
        for x, y in ((k, 0), (k, 65), (0, k), (65, k)):
            im.putpixel((x, y), (255, 255, 255, 255))
    im.save(TEX)


def main():
    tex()
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    n1, n2 = s.count(FILL), s.count(EDGE)
    if n1 != 22 or n2 != 22:
        raise SystemExit('fgsrail: %d fills, %d edges' % (n1, n2))
    s = s.replace(FILL, HEAD + '<texture border="32" colordiffuse="$VAR[FG_Strip]">$VAR[FGS_RailFill]</texture>')
    s = s.replace(EDGE, HEAD + '<texture border="32" colordiffuse="$VAR[FGS_RailEdgeCol]">$VAR[FGS_RailEdge]</texture>')
    k = s.index('<variable name="FG_Rail80">')
    k = s.rfind('\n', 0, k) + 1
    s = s[:k] + '\t' + VARS + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgsrail: Includes_Fused.xml')


if __name__ == '__main__':
    main()
