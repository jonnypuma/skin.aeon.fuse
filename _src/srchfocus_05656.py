# -*- coding: utf-8 -*-
"""0.56.56 Live TV Search results (FGS_Search, Fusion's page, in Aeon / Aeon Glass since pvrport): the focused row used
Fusion's dark bar (fg/fgs_bar_dk) with white ink in every look. Aeon gets its white bar, Aeon Glass its near-white one,
both square, with dark ink while the list has focus (white again when it has not, the bar hidden); Fusion unchanged.
Run after _src/pvrport_05656.py. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
MARK = '<!-- 0.56.56 srchfocus -->'
ON = '!$EXP[FGS] + Control.HasFocus(50)'
VARS = ('\t' + MARK +
        '<variable name="Srch_BarTex"><value condition="$EXP[FGS]">fg/fgs_bar_dk.png</value><value>common/white.png</value></variable>'
        '<variable name="Srch_BarCol"><value condition="Skin.HasSetting(aeon.vglass) + !$EXP[FGS]">e6ffffff</value><value>ffffffff</value></variable>'
        '<variable name="Srch_Ink"><value condition="%s">ff101215</value><value>ffffffff</value></variable>'
        '<variable name="Srch_Ink2"><value condition="%s">99101215</value><value>8cffffff</value></variable>'
        '<variable name="Srch_Icon"><value condition="%s">99101215</value><value>99ffffff</value></variable>\n' % (ON, ON, ON))


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index('<include name="FGS_Search">')
    j = s.index('\n', i)
    b = s[i:j]
    k = b.index('<focusedlayout')
    e = b.index('</focusedlayout>', k)
    f = b[k:e]
    old_bar = '<texture border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texture>'
    assert f.count(old_bar) == 1
    f = f.replace(old_bar, '<texture border="20" colordiffuse="$VAR[Srch_BarCol]">$VAR[Srch_BarTex]</texture>')
    n1 = f.count('<textcolor>ffffffff</textcolor>')
    f = f.replace('<textcolor>ffffffff</textcolor>', '<textcolor>$VAR[Srch_Ink]</textcolor>')
    f = f.replace('<textcolor>8cffffff</textcolor>', '<textcolor>$VAR[Srch_Ink2]</textcolor>')
    f = f.replace('colordiffuse="99ffffff">icons/af3/magnifying-glass.png', 'colordiffuse="$VAR[Srch_Icon]">icons/af3/magnifying-glass.png')
    s = s[:i] + b[:k] + f + b[e:] + s[j:]
    k = s.index('<include name="FGS_Search">')      # (the include line has no leading tab)
    s = s[:k] + VARS.lstrip('\t') + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('srchfocus: Includes_FGSWin.xml', n1, 'labels')


if __name__ == '__main__':
    main()
