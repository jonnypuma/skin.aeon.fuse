# -*- coding: utf-8 -*-
"""0.56.56 Fusion offset slider (Slider_PageFGS: subtitle offset / audio delay; user's canvas note on the Fusion
subtitles tab: "do we have the same subtitle offset view with a slider like this?" - it has: choosing the offset
hides the whole panel and this ruler comes up over the picture). Its sheet was drawn rounded with a soft shadow
(fg/sh16, fg/r24, fg/e24); Fusion is hard-edged: a square dark sheet with 1 px frame lines. Ruler, ticks, centre line
and the gold marker unchanged. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
MARK = '<!-- 0.56.56 fgsslider -->'
OLD = ('<control type="image"><left>440</left><top>20</top><width>1040</width><height>280</height><texture border="56" colordiffuse="$VAR[FG_ShadowColM]">fg/sh16.png</texture></control>'
       '<control type="image"><left>480</left><top>60</top><width>960</width><height>200</height><texture border="24" colordiffuse="eb080a0c">fg/r24.png</texture></control>'
       '<control type="image"><left>480</left><top>60</top><width>960</width><height>200</height><texture border="24" colordiffuse="29ffffff">fg/e24.png</texture></control>')
NEW = (MARK + '<control type="image"><left>480</left><top>60</top><width>960</width><height>200</height><texture colordiffuse="eb080a0c">common/white.png</texture></control>'
       '<control type="group"><left>480</left><top>60</top><include content="FGS_LineFrame"><param name="w" value="960"/><param name="h" value="200"/></include></control>')


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index('<include name="Slider_PageFGS">')
    if s.count(OLD, i, i + 3000) != 1:
        raise SystemExit('fgsslider: anchor')
    k = s.index(OLD, i)
    s = s[:k] + NEW + s[k + len(OLD):]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgsslider: Includes_FGSWin.xml')


if __name__ == '__main__':
    main()
