# -*- coding: utf-8 -*-
"""0.56.56 Fusion TV guide (user's canvas note: "add small current time pill above the yellow dot"): a small accent
pill with the clock sits in the ruler right above the now dot. Kodi gives the skin no x for "now", so the ruler draws
it: each ruler item is half an hour (269 px), and the item whose label is the half hour now runs in
(Window(Home).Property(aeon.gd.half), helper 0.3.128) shows the pill at that minute's place (aeon.gd.min, 0..29, one
of 30 positions 9 px apart). It moves with the grid when the grid scrolls. The ruler label the pill would cover is
hidden (aeon.gd.hidelbl). Only while the focused programme is today (aeon.gd.cur 1), so a later day's same half hour
shows none. Fusion only. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
MARK = '<!-- 0.56.56 nowpill -->'
UNIT = 269            # rulerlayout width (6 blocks of 5 minutes)
PW, PH, PT = 72, 24, 5  # pill width / height / top (the dot is at 32..41 of the 46 px ruler)


def pill():
    out = ['<control type="group">' + MARK +
           '<visible>$EXP[FGS] + String.IsEqual(Window(Home).Property(aeon.gd.cur),1)'
           ' + String.IsEqual(ListItem.Label,Window(Home).Property(aeon.gd.half))</visible>']
    for m in range(30):
        x = round(m * UNIT / 30.0) - PW // 2
        out.append('<control type="group"><left>%d</left><top>%d</top>'
                   '<visible>String.IsEqual(Window(Home).Property(aeon.gd.min),%d)</visible>'
                   '<control type="image"><width>%d</width><height>%d</height><texture border="12" colordiffuse="fg_mark">fg/r12.png</texture></control>'
                   '<control type="label"><width>%d</width><height>%d</height><align>center</align><aligny>center</aligny>'
                   '<font>st_cap_16</font><textcolor>ff0b0d11</textcolor><label>$INFO[System.Time]</label></control>'
                   '</control>' % (x, PT, m, PW, PH, PW, PH))
    out.append('</control>')
    return ''.join(out)


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index('<include name="Misc_EPGLayouts_fg">')
    a = s.index('<rulerlayout', i)
    e = s.index('</rulerlayout>', a)
    b = s[a:e]
    old = '<label>$INFO[ListItem.Label]</label><visible>String.Contains(ListItem.Label,:)</visible></control>'
    assert b.count(old) == 1
    b = b.replace(old, '<label>$INFO[ListItem.Label]</label><visible>String.Contains(ListItem.Label,:)</visible>'
                  '<visible>!$EXP[FGS] | !String.IsEqual(ListItem.Label,Window(Home).Property(aeon.gd.hidelbl))</visible></control>')
    b = b.rstrip('\t') + '\t' + pill() + '\n\t\t'
    s = s[:a] + b + s[e:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('nowpill: Includes_Fused.xml')


if __name__ == '__main__':
    main()
