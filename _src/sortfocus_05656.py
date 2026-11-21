# -*- coding: utf-8 -*-
"""0.56.56 Sort and show only (dialog 1179, written by _src/sortshow_05653.py in the Fusion style for every look): the
focus bar follows the look (user's canvas notes: Aeon "Aeon has white focus bar", Fused Glass "Needs a rounded style"):
  Fusion       fg/fgs_bar_dk.png (dark bar, light edge), white ink - as built
  Fused Glass  rounded white bar (fg/r16.png), dark ink
  Aeon Glass   near-white square bar, dark ink (its list focus)
  Aeon         white square bar, dark ink
In Fused Glass the frame's four outer lines give way to a rounded frosted card (fg/r28 + its edge); the column divider stays.
Run after _src/sortshow_05653.py. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
OLD_TEX = '<texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus>'
NEW_TEX = '<include>SortShow_FocusTex</include>'
DEFS = ('<!-- 0.56.56 sortfocus -->'
        '<include name="SortShow_FocusTex">'
        '<include condition="$EXP[FGS]">SortShow_FocusTex_fgs</include>'
        '<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">SortShow_FocusTex_fg</include>'
        '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">SortShow_FocusTex_ag</include>'
        '<include condition="!Skin.HasSetting(aeon.vglass)">SortShow_FocusTex_aeon</include>'
        '</include>'
        '<include name="SortShow_FocusTex_fgs"><texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus></include>'
        '<include name="SortShow_FocusTex_fg"><texturefocus border="16" colordiffuse="ffffffff">fg/r16.png</texturefocus></include>'
        '<include name="SortShow_FocusTex_ag"><texturefocus colordiffuse="e6ffffff">common/white.png</texturefocus></include>'
        '<include name="SortShow_FocusTex_aeon"><texturefocus colordiffuse="ffffffff">common/white.png</texturefocus></include>'
        '<variable name="SortShow_FocInk"><value condition="$EXP[FGS]">ffffffff</value><value>ff101215</value></variable>\n')


LINE = '<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texture colordiffuse="'
EDGES = [(120, 108, 1701, 1), (120, 960, 1701, 1), (120, 108, 1, 852), (1820, 108, 1, 852)]
NOTFG = '<visible>!Skin.HasSetting(aeon.fglass) | $EXP[FGS]</visible>'
CARD = ('<control type="group"><visible>Skin.HasSetting(aeon.fglass) + !$EXP[FGS]</visible><!-- 0.56.56 sortfocus: Fused Glass card -->'
        '<control type="image"><left>120</left><top>108</top><width>1701</width><height>853</height><texture border="28" colordiffuse="$VAR[FG_Frost]">fg/r28.png</texture></control>'
        '<control type="image"><left>120</left><top>108</top><width>1701</width><height>853</height><texture border="28" colordiffuse="$VAR[FG_Edge]">fg/e28.png</texture></control>'
        '</control>')


def frame(body):
    if 'sortfocus: Fused Glass card' in body:
        return body
    first = None
    for x, y, w, h in EDGES:
        k = body.index(LINE % (x, y, w, h))
        e = body.index('</control>', k)
        body = body[:e] + NOTFG + body[e:]
        first = k if first is None else min(first, k)
    return body[:first] + CARD + body[first:]


def main():
    s = io.open(P, encoding='utf-8').read()
    o = s
    for kind in ('movies', 'tvshows', 'albums', 'artists'):
        i = s.index('<include name="SortShow_%s">' % kind)
        j = s.index('</include>\n', s.index('<include content="FGS_DlgBack"/>', i))  # the block is one line
        j = s.index('\n', i)
        body = s[i:j]
        body = re.sub(r'(<control type="button" id="\d+">(?:(?!</control>).)*?)<focusedcolor>ffffffff</focusedcolor>((?:(?!</control>).)*?)'
                      + re.escape(OLD_TEX),
                      lambda m: m.group(1) + '<focusedcolor>$VAR[SortShow_FocInk]</focusedcolor>' + m.group(2) + NEW_TEX, body)
        body = frame(body)
        s = s[:i] + body + s[j:]
    if '<!-- 0.56.56 sortfocus -->' not in s:
        k = s.index('<include name="SortShow_movies">')
        s = s[:k] + DEFS + s[k:]
    if s != o:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('sortfocus: Includes_FGSWin.xml', s.count(NEW_TEX), 'buttons')


if __name__ == '__main__':
    main()
