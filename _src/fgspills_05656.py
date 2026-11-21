# -*- coding: utf-8 -*-
"""0.56.56 Fusion sort / view pills (the sub-nav buttons above media windows: Pictures, Programs, Videos and the other
windows built on AG_SubNavButton(_L) / Misc_SubNavRadio(_L); FG_SubNavNoFocus / FG_SubNavFocus(_L)): Fusion drew them
as Fused Glass's rounded pills. Fusion's buttons are hard-edged: a square of the same fill at rest, a square white bar
with focus (the dark ink stays), the focus animation kept. Fused Glass keeps its pills. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
REPL = [
    ('\t\t<include condition="Skin.HasSetting(aeon.fglass)">FG_SubNavNoFocus_fg</include>\n',
     '\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_SubNavNoFocus_fg</include>\n'
     '\t\t<include condition="$EXP[FGS]">FG_SubNavNoFocus_fgs</include><!-- 0.56.56 fgspills -->\n'),
]
FOCUS_OLD = '\t\t<include condition="Skin.HasSetting(aeon.fglass)">FG_SubNavFocus_fg</include>\n'
FOCUS_NEW = ('\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_SubNavFocus_fg</include>\n'
             '\t\t<include condition="$EXP[FGS]">FG_SubNavFocus_fgs</include><!-- 0.56.56 fgspills -->\n')
DEFS = ('\t<!-- 0.56.56 fgspills: Fusion sub-nav buttons, square -->\n'
        '\t<include name="FG_SubNavNoFocus_fgs"><texturenofocus colordiffuse="fg_sel">common/white.png</texturenofocus></include>\n'
        '\t<include name="FG_SubNavFocus_fgs"><include>FG_LandFocus</include><texturefocus colordiffuse="ffffffff">common/white.png</texturefocus></include>\n')


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'fgspills: Fusion sub-nav buttons' in s:
        return
    for old, new in REPL:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    i = s.index('\t<include name="FG_SubNavFocus">')
    j = s.index('\t<include name="FG_SubNavFocus_fg">')
    block = s[i:j]
    n = block.count(FOCUS_OLD)
    assert n == 2, n                      # FG_SubNavFocus and FG_SubNavFocus_L
    s = s[:i] + block.replace(FOCUS_OLD, FOCUS_NEW) + s[j:]
    k = s.index('\t<include name="FG_SubNavNoFocus">')
    s = s[:k] + DEFS + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgspills: Includes_Fused.xml')


if __name__ == '__main__':
    main()
