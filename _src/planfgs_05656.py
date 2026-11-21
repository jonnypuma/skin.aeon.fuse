# -*- coding: utf-8 -*-
"""0.56.56 Fusion Planner (user's canvas note on Fusion Planner: "needs to be redone in Fused Glass style, hard edges,
button style etc." - the Fused Glass style is Fusion now): Fusion drew the Planner exactly as Fused Glass. Fusion keeps
the rounded artwork (thumbnails) and draws the rest hard-edged:
  - the row focus (FG_FocusTex, a white pill) -> a square white bar (Pl_FocusTex), dark ink unchanged
  - the day tabs and the band behind a day (fg/r16) -> square (Pl_R16)
  - the week title box (fg/r32 + fg/e32) -> a square fill and outline (Pl_R32 / Pl_E32)
  - the option buttons' resting outline (FG_PlBtnNoFocus) -> a square outline in Fusion
  - the Fused Glass header pills (FG_PlannerTop, fg/r22 focus / resting textures) -> square in Fusion (Pl_Pill*)
Fused Glass, Aeon and Aeon Glass unchanged. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
VARS = ('\t<!-- 0.56.56 planfgs: Fusion Planner hard-edged -->\n'
        '\t<variable name="Pl_FocusTex"><value condition="$EXP[FGS]">common/white.png</value><value>$VAR[FG_FocusTex]</value></variable>\n'
        '\t<variable name="Pl_R16"><value condition="$EXP[FGS]">common/white.png</value><value>fg/r16.png</value></variable>\n'
        '\t<variable name="Pl_R32"><value condition="$EXP[FGS]">common/white.png</value><value>fg/r32.png</value></variable>\n'
        '\t<variable name="Pl_E32"><value condition="$EXP[FGS]">common/rect_outline_1.png</value><value>fg/e32.png</value></variable>\n'
        '\t<include name="FG_PlBtnNoFocus_fgs"><texturenofocus border="10" colordiffuse="33ffffff">common/rect_outline_1.png</texturenofocus></include>\n')


def planner_inc_body(s):
    s = s.replace('>$VAR[FG_FocusTex]<', '>$VAR[Pl_FocusTex]<')
    return s.replace('colordiffuse="50000000">fg/r16.png<', 'colordiffuse="50000000">$VAR[Pl_R16]<')


def planner_custom(s):
    s = s.replace('>$VAR[FG_FocusTex]<', '>$VAR[Pl_FocusTex]<')
    s = s.replace('>fg/r16.png<', '>$VAR[Pl_R16]<')
    s = s.replace('>fg/r32.png<', '>$VAR[Pl_R32]<').replace('>fg/e32.png<', '>$VAR[Pl_E32]<')
    return s


def planner_inc(s):
    # (the definitions hold $VAR[FG_FocusTex] themselves: replace only outside them, or Pl_FocusTex points at itself and
    # Kodi crashes in an endless $VAR loop - it did on the box, 2026-11-21)
    head, sep, body = s.partition('<!-- 0.56.56 planfgs: Fusion Planner hard-edged -->')
    if sep:
        k = body.index('FG_PlBtnNoFocus_fgs')
        k = body.index('</include>', k) + len('</include>')
        return head + sep + body[:k] + planner_inc_body(body[k:])
    s = planner_inc_body(s)
    if '<!-- 0.56.56 planfgs' not in s:
        k = s.index('<includes>') + len('<includes>\n')
        s = s[:k] + VARS + s[k:]
    return s


def fused(s):
    old = ('\t\t<include condition="Skin.HasSetting(aeon.fglass)">FG_PlBtnNoFocus_fg</include>\n'
           '\t\t<include condition="!Skin.HasSetting(aeon.fglass)">Aeon_TexBtnNoFocus</include>\n')
    new = ('\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_PlBtnNoFocus_fg</include>\n'
           '\t\t<include condition="$EXP[FGS]">FG_PlBtnNoFocus_fgs</include><!-- 0.56.56 planfgs -->\n'
           '\t\t<include condition="!Skin.HasSetting(aeon.fglass)">Aeon_TexBtnNoFocus</include>\n')
    if new in s:
        return s
    if old not in s:
        raise SystemExit('planfgs: FG_PlBtnNoFocus anchor')
    return s.replace(old, new, 1)


PILL_NF = '<texturenofocus border="22" colordiffuse="fg_sel">fg/r22.png</texturenofocus>'
PILL_F = '<texturefocus border="22" colordiffuse="ffffffff">fg/r22.png</texturefocus>'
PILL_DEFS = ('\t<!-- 0.56.56 planfgs: header pills, square in Fusion -->\n'
             '\t<include name="Pl_PillNoFocus"><include condition="$EXP[FGS]">Pl_PillNoFocus_fgs</include><include condition="!$EXP[FGS]">Pl_PillNoFocus_fg</include></include>\n'
             '\t<include name="Pl_PillNoFocus_fg">' + PILL_NF + '</include>\n'
             '\t<include name="Pl_PillNoFocus_fgs"><texturenofocus colordiffuse="fg_sel">common/white.png</texturenofocus></include>\n'
             '\t<include name="Pl_PillFocus"><include condition="$EXP[FGS]">Pl_PillFocus_fgs</include><include condition="!$EXP[FGS]">Pl_PillFocus_fg</include></include>\n'
             '\t<include name="Pl_PillFocus_fg">' + PILL_F + '</include>\n'
             '\t<include name="Pl_PillFocus_fgs"><texturefocus colordiffuse="ffffffff">common/white.png</texturefocus></include>\n')


def pills(s):
    i = s.index('<include name="FG_PlannerTop">')
    j = s.index('\n\t</include>', i)
    b = s[i:j].replace(PILL_NF, '<include>Pl_PillNoFocus</include>').replace(PILL_F, '<include>Pl_PillFocus</include>')
    s = s[:i] + b + s[j:]
    if 'planfgs: header pills' not in s:
        k = s.index('\t<include name="FG_PlannerTop">')
        s = s[:k] + PILL_DEFS + s[k:]
    return s


def rw(name, fn):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('planfgs:', name)


def main():
    rw('Includes_Planner.xml', planner_inc)
    rw('Custom_1168_Planner.xml', planner_custom)
    rw('Includes_Fused.xml', fused)
    rw('Includes_Fused.xml', pills)


if __name__ == '__main__':
    main()
