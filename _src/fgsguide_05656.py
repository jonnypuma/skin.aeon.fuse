# -*- coding: utf-8 -*-
"""0.56.56 Fusion TV guide (user's canvas note: "needs to be redone in Fusion style, be creative"). The guide was the
Fused Glass page in both fglass looks. Fusion now draws it in its own language, Fused Glass is unchanged:
- the grid panel is a square dark sheet with 1 px frame lines (FGS_LineFrame), a shaded ruler band with a rule under
  it and a rule between the channel column and the programmes - a ledger;
- programme cells are square; the focused one is Fusion's dark bar (fg/fgs_bar_dk) with white ink (the gold ring is
  gone); programmes airing now carry a 3 px gold edge on the left (fg/fgs_cell_now.png, border 4,0,0,0, so Kodi's
  stretching keeps it 3 px);
- the channel column's focus tint is square; the channel logos stay in their rounded tiles (Fusion keeps rounded art);
- the weekday chips, the group button and the Now tag are square: outline when idle, the dark bar when focused, with
  white ink.
Run after _src/round3_05656.py and _src/nowpill_05656.py. Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
FU = os.path.join(D, 'Includes_Fused.xml')
FW = os.path.join(D, 'Includes_FGSWin.xml')
MARK = '<!-- 0.56.56 fgsguide -->'

VARS = (MARK +
        '<variable name="FGE_CellTex"><value condition="$EXP[FGS]">common/white.png</value><value>fg/r12.png</value></variable>'
        '<variable name="FGE_BarTex"><value condition="$EXP[FGS] + Control.HasFocus(50)">fg/fgs_bar_dk.png</value><value condition="$EXP[FGS]">common/white.png</value><value>fg/r12.png</value></variable>'
        '<variable name="FGG_Pill22"><value condition="$EXP[FGS]">common/white.png</value><value>fg/r22.png</value></variable>'
        '<variable name="FGS_DkInk"><value condition="$EXP[FGS]">ffffffff</value><value>$VAR[Aeon_OnBarInk]</value></variable>\n\t')

INCS = ('\t<include name="FGG_BtnTex"><!-- 0.56.56 fgsguide: the guide\'s group button, square in Fusion -->'
        '<include condition="$EXP[FGS]">FGG_BtnTex_sq</include><include condition="!$EXP[FGS]">FGG_BtnTex_rd</include></include>\n'
        '\t<include name="FGG_BtnTex_sq"><texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus>'
        '<texturenofocus border="10" colordiffuse="33ffffff">common/rect_outline_1.png</texturenofocus></include>\n'
        '\t<include name="FGG_BtnTex_rd"><texturefocus border="20" colordiffuse="$VAR[FG_PillFocusCol]">fg/r22.png</texturefocus>'
        '<texturenofocus border="20" colordiffuse="1affffff">fg/r22.png</texturenofocus></include>\n')

DAYINCS = ('<include name="FGS_GdTex"><!-- 0.56.56 fgsguide: weekday chips, square in Fusion -->'
           '<include content="FGS_GdTex_sq" condition="$EXP[FGS]"><param name="edge" value="$PARAM[edge]"/></include>'
           '<include content="FGS_GdTex_rd" condition="!$EXP[FGS]"><param name="edge" value="$PARAM[edge]"/></include></include>\n'
           '<include name="FGS_GdTex_sq"><focusedcolor>ffffffff</focusedcolor><texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus>'
           '<texturenofocus border="10" colordiffuse="$PARAM[edge]">common/rect_outline_1.png</texturenofocus></include>\n'
           '<include name="FGS_GdTex_rd"><focusedcolor>ff0b0d11</focusedcolor><texturefocus border="22" colordiffuse="ffffffff">fg/r22.png</texturefocus>'
           '<texturenofocus border="22" colordiffuse="$PARAM[edge]">fg/e22.png</texturenofocus></include>\n')

PANEL = ('<control type="group">' + MARK + '<visible>$EXP[FGS]</visible><left>96</left><top>436</top>'
         '<control type="image"><width>1728</width><height>606</height><texture colordiffuse="$VAR[FG_Frost]">common/white.png</texture></control>'
         '<control type="image"><left>352</left><top>18</top><width>1344</width><height>46</height><texture colordiffuse="0fffffff">common/white.png</texture></control>'
         '<control type="image"><left>0</left><top>64</top><width>1728</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>'
         '<control type="image"><left>352</left><top>18</top><width>1</width><height>588</height><texture colordiffuse="24ffffff">common/white.png</texture></control>'
         '<include content="FGS_LineFrame"><param name="w" value="1728"/><param name="h" value="606"/></include>'
         '</control>')


def rep(b, old, new, n=None):
    c = b.count(old)
    if n is not None and c != n:
        raise SystemExit('fgsguide: %d x %r' % (c, old[:80]))
    if c == 0:
        raise SystemExit('fgsguide: missing %r' % old[:80])
    return b.replace(old, new)


def fused(s):
    # --- the guide's back: panel, Now tag, group button, typed-number pill
    i = s.index('<include name="FG_PVRGuideBack">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    for img in ('<control type="image"><left>56</left><top>396</top><width>1808</width><height>686</height><texture border="72" colordiffuse="$VAR[FG_PanelSh_80]">$VAR[FG_Sh_sho32]</texture></control>',
                '<control type="image"><left>96</left><top>436</top><width>1728</width><height>606</height><texture border="32" colordiffuse="$VAR[FG_Frost]">fg/r32.png</texture></control>'):
        b = rep(b, img, img.replace('</control>', '<visible>!$EXP[FGS]</visible></control>'), 1)
    edge = '<control type="image"><left>96</left><top>436</top><width>1728</width><height>606</height><texture border="32" colordiffuse="$VAR[FG_Edge]">fg/e32.png</texture></control>'
    b = rep(b, edge, edge.replace('</control>', '<visible>!$EXP[FGS]</visible></control>') + PANEL, 1)
    now_vis = '<visible>Integer.IsGreater(Container(50).ListItem.Progress,0) + Integer.IsLess(Container(50).ListItem.Progress,100)</visible></control>'
    tex = '<texturenofocus border="15" colordiffuse="38e8b04b">fg/r16.png</texturenofocus><texturefocus border="15" colordiffuse="38e8b04b">fg/r16.png</texturefocus>'
    k = 0
    while True:
        k = b.find(tex + now_vis, k)
        if k < 0:
            break
        a = b.rfind('<control type="button">', 0, k)
        e = k + len(tex + now_vis)
        btn = b[a:e]
        rd = btn.replace(now_vis, now_vis.replace('</visible></control>', '</visible><visible>!$EXP[FGS]</visible></control>'))
        sq = btn.replace(tex, tex.replace('fg/r16.png', 'common/white.png')).replace(now_vis, now_vis.replace('</visible></control>', '</visible><visible>$EXP[FGS]</visible></control>'))
        b = b[:a] + rd + sq + b[e:]
        k = a + len(rd + sq)
    b = rep(b, '<label></label><texturefocus border="20" colordiffuse="$VAR[FG_PillFocusCol]">fg/r22.png</texturefocus><texturenofocus border="20" colordiffuse="1affffff">fg/r22.png</texturenofocus><onclick>SendClick(28)</onclick>',
            '<label></label><include>FGG_BtnTex</include><onclick>SendClick(28)</onclick>', 1)
    for ctl in ('aeon/icons/layers.png</texture><visible>Control.HasFocus(6056)</visible>',
                '<label>$INFO[Control.GetLabel(30)]</label><visible>Control.HasFocus(6056)</visible>',
                'aeon/icons/chevron_down.png</texture><visible>Control.HasFocus(6056)</visible>'):
        a = b.index(ctl)
        c = b.rfind('$VAR[Aeon_OnBarInk]', 0, a)
        b = b[:c] + '$VAR[FGS_DkInk]' + b[c + len('$VAR[Aeon_OnBarInk]'):]
    b = rep(b, '<control type="image"><left>128</left><top>456</top><width>290</width><height>40</height><texture border="20" colordiffuse="$VAR[Aeon_Accent]">fg/r22.png</texture></control>',
            '<control type="image"><left>128</left><top>456</top><width>290</width><height>40</height><texture border="20" colordiffuse="$VAR[Aeon_Accent]">$VAR[FGG_Pill22]</texture></control>', 1)
    s = s[:i] + b + s[j:]
    # --- the grid layouts
    i = s.index('<include name="Misc_EPGLayouts_fg">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    a = b.index('<focusedchannellayout')
    e = b.index('</focusedchannellayout>', a)
    fc = b[a:e]
    fc = rep(fc, '<texture border="12" colordiffuse="17ffffff">fg/r12.png</texture><visible>Control.HasFocus(50)</visible>',
             '<texture border="12" colordiffuse="17ffffff">$VAR[FGE_CellTex]</texture><visible>Control.HasFocus(50)</visible>', 1)
    b = b[:a] + fc + b[e:]
    a = b.index('<itemlayout')
    il = b[a:]
    il = rep(il, 'colordiffuse="14ffffff">fg/r12.png</texture>', 'colordiffuse="14ffffff">$VAR[FGE_CellTex]</texture>', 1)
    il = rep(il, 'colordiffuse="0fffffff">fg/r12.png</texture>', 'colordiffuse="0fffffff">$VAR[FGE_CellTex]</texture>', 1)
    il = rep(il, 'colordiffuse="08ffffff">fg/r12.png</texture>', 'colordiffuse="08ffffff">$VAR[FGE_CellTex]</texture>', 1)
    now = ('<visible>Integer.IsGreater(ListItem.Progress,0) + Integer.IsLess(ListItem.Progress,100)</visible></control>')
    stripe = ('<control type="image"><left>3</left><top>4</top><width>34</width><height>57</height>'
              '<texture border="4,0,0,0" colordiffuse="fg_mark">fg/fgs_cell_now.png</texture>'
              '<visible>$EXP[FGS] + Integer.IsGreater(ListItem.Progress,0) + Integer.IsLess(ListItem.Progress,100)</visible></control>')
    k = il.index(now) + len(now)                        # after the itemlayout's "airing" tint
    il = il[:k] + stripe + il[k:]
    il = rep(il, '<texture border="12" colordiffuse="$VAR[FGE_Bar]">fg/r12.png</texture>',
             '<texture border="12" colordiffuse="$VAR[FGE_Bar]">$VAR[FGE_BarTex]</texture>', 1)
    ring = ('<control type="image" id="3"><left>0</left><top>1</top><width>40</width><height>63</height><texture border="15" colordiffuse="fg_mark">fg/ring12.png</texture><visible>$EXP[FGS]</visible><visible>Control.HasFocus(50)</visible></control>')
    il = rep(il, ring, stripe.replace('<visible>$EXP[FGS] +', '<visible>$EXP[FGS] + !Control.HasFocus(50) +'), 1)
    b = b[:a] + il
    s = s[:i] + b + s[j:]
    # the bar colour: the dark bar draws as is in Fusion
    s = rep(s, '<variable name="FGE_Bar"><value condition="$EXP[FGS]">33ffffff</value><value>ffffffff</value></variable>',
            '<variable name="FGE_Bar"><value condition="$EXP[FGS] + Control.HasFocus(50)">ffffffff</value><value condition="$EXP[FGS]">33ffffff</value><value>ffffffff</value></variable>', 1)
    k = s.index('<include name="FG_PVRGuideBack">')
    s = s[:k] + VARS + INCS.lstrip('\t') + '\t' + s[k:]
    return s


def fgswin(s):
    i = s.index('<include name="FGS_GuideDays">')
    j = s.index('\n', i)
    b = s[i:j]
    for n in range(1, 9):
        old = ('<focusedcolor>ff0b0d11</focusedcolor><textoffsetx>22</textoffsetx><align>center</align><aligny>center</aligny>'
               '<texturefocus border="22" colordiffuse="ffffffff">fg/r22.png</texturefocus>'
               '<texturenofocus border="22" colordiffuse="$VAR[FGS_GdInk%dEdge]">fg/e22.png</texturenofocus>' % n)
        new = ('<textoffsetx>22</textoffsetx><align>center</align><aligny>center</aligny>'
               '<include content="FGS_GdTex"><param name="edge" value="$VAR[FGS_GdInk%dEdge]"/></include>' % n)
        b = rep(b, old, new, 1)
    return s[:i] + DAYINCS + b + s[j:]


def main():
    s = io.open(FU, encoding='utf-8').read()
    if MARK not in s:
        s = fused(s)
        io.open(FU, 'w', encoding='utf-8', newline='\n').write(s)
        print('fgsguide: Includes_Fused.xml')
    s = io.open(FW, encoding='utf-8').read()
    if '<include name="FGS_GdTex">' not in s:
        s = fgswin(s)
        io.open(FW, 'w', encoding='utf-8', newline='\n').write(s)
        print('fgsguide: Includes_FGSWin.xml')


if __name__ == '__main__':
    main()
