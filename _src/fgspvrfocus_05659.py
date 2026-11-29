# -*- coding: utf-8 -*-
"""0.56.59 fgspvrfocus: Live TV's guide tools, the channel list over TV and the channel's programmes drew the Fused
Glass focus (a white rounded pill set in, dark ink) in Fusion too. The user's canvas notes (board 14, Fusion column,
2026-11-28): "not in Fusion style, look at focus bar". In Fusion they now take Fusion's bar (fg/fgs_bar.png, white
ink), the guide tools' rows running the panel's full width. Every other look is unchanged. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = '0.56.59 fgspvrfocus'


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, s):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='').write(s)


# 1. the programme list (Misc_PVRRowLayouts, the channel's programmes)
s = rd('Includes_Misc.xml')
a = s.index('<include name="Misc_PVRRowLayouts">')
b = s.index('\n\t</include>', a)
blk = s[a:b]
if MARK not in blk:
    blk = blk.replace('$VAR[Aeon_MenuFocusTex]', '$VAR[FGS_Aeon_MenuFocusTex]').replace('$VAR[Aeon_OnBarInk]', '$VAR[FGS_Aeon_OnBarInk]')
    blk = blk.replace('<include name="Misc_PVRRowLayouts">', '<include name="Misc_PVRRowLayouts"><!-- %s -->' % MARK, 1)
    wr('Includes_Misc.xml', s[:a] + blk + s[b:])

# 2. the channel list over TV (FG_ChOSD): its focused row
s = rd('Includes_Fused.xml')
a = s.index('<include name="FG_ChOSD">')
b = s.index('\n\t</include>', a)
blk = s[a:b]
if MARK not in blk:
    f0 = blk.index('<focusedlayout')
    f1 = blk.index('</focusedlayout>', f0)
    foc = blk[f0:f1]
    old = '<texture border="16" colordiffuse="$VAR[FG_PillFocusCol]">fg/r16.png</texture>'
    assert foc.count(old) == 1
    foc = foc.replace(old, '<texture border="16" colordiffuse="$VAR[PVR_FocCol]">$VAR[PVR_FocTex]</texture>')
    foc = foc.replace('$VAR[Aeon_OnBarInk]', '$VAR[FGS_Aeon_OnBarInk]')
    blk = blk[:f0] + foc + blk[f1:]
    blk = blk.replace('<include name="FG_ChOSD">', '<include name="FG_ChOSD"><!-- %s -->' % MARK, 1)
    s = s[:a] + blk + s[b:]
# the guide tools' rows: Fusion runs them the panel's width
if 'name="PVR_FocTex"' not in s:
    c = s.index('\t<include name="FG_EpgToolRow">')
    s = s[:c] + ('\t<!-- %s -->\n\t<variable name="PVR_FocTex"><value condition="$EXP[FGS]">fg/fgs_bar.png</value><value>fg/r16.png</value></variable>\n'
                 '\t<variable name="PVR_FocCol"><value condition="$EXP[FGS]">ffffffff</value><value>$VAR[FG_PillFocusCol]</value></variable>\n'
                 '\t<include name="PVR_FGSRowFocus">\n\t\t<include condition="$EXP[FGS]">PVR_FGSRowFocus_s</include>\n'
                 '\t\t<include condition="!$EXP[FGS]">Aeon_TexRowFocus</include>\n\t</include>\n'
                 '\t<include name="PVR_FGSRowFocus_s"><texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar.png</texturefocus></include>\n'
                 '\t<include name="FG_EpgToolRow_fgs"><left>0</left><width>560</width><height>72</height><textoffsetx>54</textoffsetx><texturenofocus /></include>\n'
                 % MARK) + s[c:]
    old = '\t\t<include condition="Skin.HasSetting(aeon.fglass)">FG_EpgToolRow_fg</include>'
    assert s.count(old) == 1
    s = s.replace(old, '\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_EpgToolRow_fg</include>\n'
                       '\t\t<include condition="$EXP[FGS]">FG_EpgToolRow_fgs</include>')
wr('Includes_Fused.xml', s)

# 3. the guide tools' buttons
s = rd('DialogPVRGuideControls.xml')
if MARK not in s:
    n = s.count('<include>Aeon_TexRowFocus</include>')
    s = s.replace('<include>Aeon_TexRowFocus</include>', '<include>PVR_FGSRowFocus</include>')
    s = s.replace('<focusedcolor>$VAR[Aeon_OnBarInk]</focusedcolor>', '<focusedcolor>$VAR[FGS_Aeon_OnBarInk]</focusedcolor>')
    s = s.replace('<controls>', '<controls><!-- %s: Fusion bar on the rows (%d) -->' % (MARK, n), 1)
    wr('DialogPVRGuideControls.xml', s)
print('ok')
