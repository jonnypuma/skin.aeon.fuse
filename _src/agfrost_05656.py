# -*- coding: utf-8 -*-
"""0.56.56 Aeon Glass focus = the frosted rectangle (common/aeon_row_glass.png) with white ink (user's canvas notes,
2026-11-21: "frosted focus bar, not white. general comment", "Aeon Glass uses frosted rectangle as focus bar"). Earlier
0.56.56 steps gave Aeon Glass a white / near-white bar with dark ink; this sets them to the frost:
  - the guide's focused cell (FG_EpgCellFocus_old, also the new Channels / Recordings rows) + its ink (Misc_EpgOnInk)
  - the sort panel and the Live TV pages' action buttons (SortShow_FocusTex_ag / SortShow_FocInk)
  - the Search results row (Srch_BarTex / Srch_BarCol / Srch_Ink / Srch_Ink2 / Srch_Icon)
Aeon keeps its white bar and dark ink, Fused Glass and Fusion are unchanged. Run after epgink, sortfocus, srchfocus.
Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
AG = 'Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)'


def sub(s, pat, new, name):
    t, n = re.subn(pat, new, s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit('agfrost: %s' % name)
    return t


def fused(s):
    if '<variable name="Epg_FocTex">' in s:
        return s
    return sub(s, r'<include name="FG_EpgCellFocus_old">.*?</include>',
               '<include name="FG_EpgCellFocus_old"><texture border="10" colordiffuse="$VAR[Epg_FocCol]">$VAR[Epg_FocTex]</texture></include>'
               '<!-- 0.56.56 agfrost -->'
               '<variable name="Epg_FocTex"><value condition="%s">common/aeon_row_glass.png</value><value>common/rect_square.png</value></variable>'
               '<variable name="Epg_FocCol"><value condition="%s">ffffffff</value><value>$VAR[AG_Accent]</value></variable>' % (AG, AG),
               'FG_EpgCellFocus_old')


def misc(s):
    if 'agfrost: white in Aeon Glass' in s:
        return s
    return sub(s, r'<variable name="Misc_EpgOnInk">.*?</variable>',
               '<variable name="Misc_EpgOnInk"><value>$VAR[Aeon_OnBarInk]</value></variable><!-- 0.56.56 agfrost: white in Aeon Glass (frost) -->',
               'Misc_EpgOnInk')


def fgswin(s):
    s = sub(s, r'<include name="SortShow_FocusTex_ag">.*?</include>',
            '<include name="SortShow_FocusTex_ag"><texturefocus colordiffuse="ffffffff">common/aeon_row_glass.png</texturefocus></include>',
            'SortShow_FocusTex_ag')
    s = sub(s, r'<variable name="SortShow_FocInk">.*?</variable>',
            '<variable name="SortShow_FocInk"><value condition="$EXP[FGS] | [%s]">ffffffff</value><value>ff101215</value></variable>' % AG,
            'SortShow_FocInk')
    on = '!Skin.HasSetting(aeon.vglass) + !$EXP[FGS] + Control.HasFocus(50)'
    s = sub(s, r'<variable name="Srch_BarTex">.*?</variable>',
            '<variable name="Srch_BarTex"><value condition="$EXP[FGS]">fg/fgs_bar_dk.png</value><value condition="%s">common/aeon_row_glass.png</value>'
            '<value>common/white.png</value></variable>' % AG, 'Srch_BarTex')
    s = sub(s, r'<variable name="Srch_BarCol">.*?</variable>', '<variable name="Srch_BarCol"><value>ffffffff</value></variable>', 'Srch_BarCol')
    s = sub(s, r'<variable name="Srch_Ink">.*?</variable>',
            '<variable name="Srch_Ink"><value condition="%s">ff101215</value><value>ffffffff</value></variable>' % on, 'Srch_Ink')
    s = sub(s, r'<variable name="Srch_Ink2">.*?</variable>',
            '<variable name="Srch_Ink2"><value condition="%s">99101215</value><value>8cffffff</value></variable>' % on, 'Srch_Ink2')
    s = sub(s, r'<variable name="Srch_Icon">.*?</variable>',
            '<variable name="Srch_Icon"><value condition="%s">99101215</value><value>99ffffff</value></variable>' % on, 'Srch_Icon')
    return s


def rw(name, fn):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('agfrost:', name)


def main():
    rw('Includes_Fused.xml', fused)
    rw('Includes_Misc.xml', misc)
    rw('Includes_FGSWin.xml', fgswin)


if __name__ == '__main__':
    main()
