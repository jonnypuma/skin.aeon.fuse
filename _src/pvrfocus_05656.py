# -*- coding: utf-8 -*-
"""0.56.56 Live TV Timers / Timer rules / Search pages (Fusion's, in every look since pvrport / fgtimers): their action
buttons used Fusion's dark focus bar (fg/fgs_bar_dk.png) in every look. They take the look's focus bar and ink from the
sort panel (SortShow_FocusTex / SortShow_FocInk: white in Aeon, near-white in Aeon Glass, rounded white in Fused Glass,
Fusion's own in Fusion). In Fused Glass the action row's straight frame (1 px lines) gives way to a rounded card.
Run after _src/sortfocus_05656.py (it defines the two). Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
PAGES = ('FGS_TimersWeek', 'FGS_TimerRules', 'FGS_Search')
OLD_TEX = '<texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus>'
NEW_TEX = '<include>SortShow_FocusTex</include>'
LINE = '<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texture colordiffuse="24ffffff">common/white.png</texture></control>'
ROW = [(120, 889, 1700, 1), (120, 960, 1700, 1), (120, 890, 1, 70)]
NOTFG = '<visible>!Skin.HasSetting(aeon.fglass) | $EXP[FGS]</visible>'
CARD = ('<control type="group"><visible>Skin.HasSetting(aeon.fglass) + !$EXP[FGS]</visible><!-- 0.56.56 pvrfocus: Fused Glass action row -->'
        '<control type="image"><left>120</left><top>889</top><width>1700</width><height>72</height><texture border="16" colordiffuse="$VAR[FG_Frost]">fg/r16.png</texture></control>'
        '<control type="image"><left>120</left><top>889</top><width>1700</width><height>72</height><texture border="16" colordiffuse="$VAR[FG_Edge]">fg/e16.png</texture></control>'
        '</control>')


def page(b):
    b = re.sub(r'(<control type="button" id="\d+">(?:(?!</control>).)*?)<focusedcolor>ffffffff</focusedcolor>((?:(?!</control>).)*?)' + re.escape(OLD_TEX),
               lambda m: m.group(1) + '<focusedcolor>$VAR[SortShow_FocInk]</focusedcolor>' + m.group(2) + NEW_TEX, b)
    if 'pvrfocus: Fused Glass action row' in b:
        return b
    first = None
    for x, y, w, h in ROW:
        line = LINE % (x, y, w, h)
        k = b.find(line)
        if k < 0:
            continue
        b = b[:k] + line.replace('</control>', NOTFG + '</control>') + b[k + len(line):]
        first = k if first is None else min(first, k)
    if first is not None:
        b = b[:first] + CARD + b[first:]
    return b


def main():
    s = io.open(P, encoding='utf-8').read()
    o = s
    for name in PAGES:
        i = s.index('<include name="%s">' % name)
        j = s.index('\n', i)
        s = s[:i] + page(s[i:j]) + s[j:]
    if s != o:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('pvrfocus: Includes_FGSWin.xml')


if __name__ == '__main__':
    main()
