# -*- coding: utf-8 -*-
"""0.56.56 Fusion TV channels (user's canvas note: "needs to be redone in fusion style. be creative"). Fusion gets its
own page, FGS_PVRChannels (Fused Glass keeps FG_PVRChannels). Same ids and navigation (group 9100, list 50, scroll bar
60, buttons 9201-9203), drawn as a ledger:
- left sheet: square, 1 px frame lines; a header band (CHANNELS left, group and count right) over a rule; a number
  column split off by a vertical rule; one row per channel with a hairline under it; the logo in its rounded tile
  (Fusion keeps rounded art); time and a square progress bar at the right. Focus = Fusion's dark bar, white ink.
- right sheet: ON NOW header band with the channel number; logo tile and channel name; the title large; a NOW | NEXT
  strip of two ruled cells (times, square progress, the next title); the plot; and the three buttons as one flush row
  of square cells across the foot of the sheet (PLAY, RECORD, GUIDE in capitals).
Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
FU = os.path.join(D, 'Includes_Fused.xml')
WIN = os.path.join(D, 'MyPVRChannels.xml')
MARK = '<!-- 0.56.56 fgschannels v2 -->'
W = 'common/white.png'


def img(l, t, w, h, col, tex=W, extra=''):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture colordiffuse="%s">%s</texture>%s</control>' % (l, t, w, h, col, tex, extra))


def lab(l, t, w, h, font, col, label, align='left', extra=''):
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align>'
            '<aligny>center</aligny><font>%s</font><textcolor>%s</textcolor><selectedcolor>%s</selectedcolor>'
            '<label>%s</label>%s</control>' % (l, t, w, h, align, font, col, col, label, extra))


def frame(l, t, w, h):
    return ('<control type="group"><left>%d</left><top>%d</top><include content="FGS_LineFrame"><param name="w" value="%d"/>'
            '<param name="h" value="%d"/></include></control>' % (l, t, w, h))


RH = 75          # row height: 11 rows in the 835 px list (under the sort buttons' band)
LW = 998         # list width (inside the frame lines)


def row(focused):
    out = []
    on = 'Control.HasFocus(50)'
    if focused:
        out.append('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
                   '<texture border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texture><visible>%s</visible></control>' % (LW, RH - 1, on))
        out.append(img(0, 0, LW, RH - 1, '14ffffff', extra='<visible>!%s</visible>' % on))
    out.append(img(0, RH - 1, LW, 1, '14ffffff'))                                  # ledger hairline
    num = 'ffffffff' if focused else '8cffffff'
    out.append(lab(0, 0, 84, RH - 1, 'num_22', num, '$INFO[ListItem.ChannelNumberLabel]', 'center'))
    out.append('<control type="image"><left>10</left><top>33</top><width>10</width><height>10</height>'
               '<texture colordiffuse="ffe5484d">fg/circle.png</texture><visible>ListItem.IsPlaying</visible></control>')
    out.append('<control type="image"><left>100</left><top>9</top><width>104</width><height>58</height>'
               '<texture border="12" colordiffuse="%s">fg/r12.png</texture></control>' % ('1fffffff' if focused else '12ffffff'))
    out.append('<control type="image"><left>107</left><top>13</top><width>90</width><height>50</height><aspectratio>keep</aspectratio>'
               '<texture background="true">$INFO[ListItem.Icon]</texture></control>')
    out.append(lab(224, 12, 520, 28, 'un_small_20_semibold', 'ffffffff', '$INFO[ListItem.ChannelName]'))
    out.append(lab(224, 40, 520, 24, 'un_small_20', 'ccffffff' if focused else '99ffffff', '$INFO[ListItem.Title]'))
    out.append(lab(760, 12, 214, 24, 'small_20_semibold', 'ffffffff' if focused else 'c8ffffff',
                   '$INFO[ListItem.StartTime]$INFO[ListItem.EndTime,–,]', 'right'))
    out.append(img(774, 46, 200, 4, '2effffff', extra='<visible>ListItem.HasEpg</visible>'))
    out.append('<control type="progress"><left>774</left><top>46</top><width>200</width><height>4</height>'
               '<texturebg colordiffuse="00ffffff">%s</texturebg><midtexture colordiffuse="fg_mark">%s</midtexture>'
               '<info>ListItem.Progress</info><visible>ListItem.HasEpg</visible></control>' % (W, W))
    return ''.join(out)


def button(bid, x, w, label, onclick, onleft, onright, icon=''):
    return ('<control type="button" id="%d"><left>%d</left><top>968</top><width>%d</width><height>74</height>'
            '<label>[UPPERCASE]%s[/UPPERCASE]</label><font>st_cap_16</font><align>center</align><aligny>center</aligny>'
            '<textoffsetx>%d</textoffsetx><textcolor>ccffffff</textcolor><focusedcolor>ffffffff</focusedcolor>'
            '<texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus><texturenofocus />'
            '%s<onleft>%s</onleft><onright>%s</onright><onup>noop</onup><ondown>noop</ondown><onback>50</onback></control>'
            % (bid, x, w, label, 30 if icon else 0, onclick, onleft, onright))


def page():
    C = 'Container(50).ListItem'
    o = ['\t<include name="FGS_PVRChannels">' + MARK + '\n\t\t<param name="empty_label">$ADDON[skin.aeon.fuse 32356]</param>\n\t\t<definition>\n\t\t']
    # ----- left sheet (96..1096 x 136..1042)
    o.append(img(96, 136, 1000, 906, '$VAR[FG_Frost]'))
    o.append(img(97, 137, 998, 69, '0fffffff'))       # the band the sort / order / filter buttons sit in
    o.append(img(96, 206, 1000, 1, '24ffffff'))
    o.append(img(180, 207, 1, 835, '1fffffff'))
    o.append(frame(96, 136, 1000, 906))
    o.append(lab(560, 137, 508, 69, 'hm_cap_16', 'a8ffffff',
                 '[UPPERCASE]$INFO[Control.GetLabel(29)]$INFO[Container(50).NumItems,  ·  , $LOCALIZE[19019]][/UPPERCASE]', 'right'))
    o.append('<control type="group" id="9100"><defaultcontrol always="true">50</defaultcontrol>'
             '<control type="list" id="50"><left>97</left><top>207</top><width>%d</width><height>%d</height>'
             '<onup>9001</onup><ondown>50</ondown><onleft>noop</onleft><onright>60</onright>'
             '<pagecontrol>60</pagecontrol><scrolltime tween="cubic" easing="out">200</scrolltime>'
             '<viewtype label="535">list</viewtype>'
             '<itemlayout height="%d" width="%d">%s</itemlayout><focusedlayout height="%d" width="%d">%s</focusedlayout></control>'
             '<include content="Misc_EmptyStateButton"><param name="top" value="206"/><param name="label" value="$PARAM[empty_label]"/></include>'
             '</control>' % (LW, RH * 11, RH, LW, row(False), RH, LW, row(True)))
    o.append('<include content="AG_Scrollbar"><param name="id" value="60"/><param name="left" value="1104"/><param name="top" value="207"/>'
             '<param name="height" value="835"/><param name="onleft" value="50"/><param name="onright" value="9201"/></include>')
    # ----- right sheet (1124..1824 x 136..1042)
    o.append(img(1124, 136, 700, 906, '$VAR[FG_Frost]'))
    o.append(img(1125, 137, 698, 69, '0fffffff'))
    o.append(img(1124, 206, 700, 1, '24ffffff'))
    o.append(frame(1124, 136, 700, 906))
    o.append('<control type="group"><visible>Integer.IsGreater(Container(50).NumItems,0)</visible>')
    o.append(lab(1152, 137, 300, 69, 'st_cap_16', 'ffffffff', '[UPPERCASE]$LOCALIZE[19030][/UPPERCASE]'))
    o.append(lab(1460, 137, 336, 69, 'hm_cap_16', 'a8ffffff', '[UPPERCASE]$INFO[%s.ChannelNumberLabel,$LOCALIZE[19029] ,][/UPPERCASE]' % C, 'right'))
    o.append('<control type="image"><left>1152</left><top>222</top><width>176</width><height>100</height>'
             '<texture border="16" colordiffuse="14ffffff">fg/r16.png</texture></control>')
    o.append('<control type="image"><left>1164</left><top>230</top><width>152</width><height>84</height><aspectratio>keep</aspectratio>'
             '<fadetime>200</fadetime><texture background="true">$INFO[%s.Icon]</texture></control>' % C)
    o.append('<control type="textbox"><left>1352</left><top>222</top><width>444</width><height>100</height><aligny>center</aligny>'
             '<font>un_lb_ui_28_bold</font><textcolor>ffffffff</textcolor><label>$INFO[%s.ChannelName]</label></control>' % C)
    o.append('<control type="label"><left>1152</left><top>348</top><width>644</width><height>60</height><aligny>center</aligny>'
             '<font>un_lb_font36_title</font><textcolor>ffffffff</textcolor><scroll>true</scroll><label>$INFO[%s.Title]</label></control>' % C)
    # NOW | NEXT strip (432..552), rules over and under, a divider
    o.append('<control type="group"><visible>%s.HasEpg</visible>' % C)
    o.append(img(1124, 432, 700, 1, '24ffffff'))
    o.append(img(1124, 552, 700, 1, '24ffffff'))
    o.append(img(1474, 433, 1, 119, '24ffffff'))
    o.append(img(1125, 433, 349, 119, '0affffff'))
    o.append(lab(1152, 446, 300, 24, 'hm_cap_14', 'fg_mark', '[UPPERCASE]$LOCALIZE[19030][/UPPERCASE]'))
    o.append(lab(1152, 474, 300, 30, 'small_20_bold', 'ffffffff', '$INFO[%s.StartTime]$INFO[%s.EndTime,–,]' % (C, C)))
    o.append(img(1152, 514, 294, 6, '2effffff'))
    o.append('<control type="progress"><left>1152</left><top>514</top><width>294</width><height>6</height>'
             '<texturebg colordiffuse="00ffffff">%s</texturebg><midtexture colordiffuse="fg_mark">%s</midtexture>'
             '<info>%s.Progress</info></control>' % (W, W, C))
    o.append(lab(1152, 522, 294, 26, 'hm_cap_14', 'a8ffffff',
                 '[UPPERCASE]$INFO[%s.Duration(mins),, $ADDON[skin.aeon.fuse 32220]][/UPPERCASE]' % C))
    o.append(lab(1502, 446, 300, 24, 'hm_cap_14', 'a8ffffff', '[UPPERCASE]$LOCALIZE[19031][/UPPERCASE]'))
    o.append(lab(1502, 474, 296, 30, 'small_20_bold', 'ffffffff', '$INFO[%s.NextStartTime]$INFO[%s.NextEndTime,–,]' % (C, C)))
    o.append('<control type="textbox"><left>1502</left><top>506</top><width>296</width><height>44</height>'
             '<font>un_small_20</font><textcolor>ccffffff</textcolor><label>$INFO[%s.NextTitle]</label></control>' % C)
    o.append('</control>')
    o.append('<control type="textbox"><left>1152</left><top>580</top><width>644</width><height>360</height><font>pl_body_24</font>'
             '<textcolor>ccffffff</textcolor><label>$INFO[%s.Plot]</label>'
             '<autoscroll delay="6000" time="3000" repeat="10000">true</autoscroll></control>' % C)
    # the foot: three flush square cells (968..1042)
    o.append(img(1124, 967, 700, 1, '24ffffff'))
    o.append(img(1357, 968, 1, 74, '24ffffff'))
    o.append(img(1590, 968, 1, 74, '24ffffff'))
    o.append(button(9201, 1125, 232, '$LOCALIZE[208]', '<onclick>SetFocus(50)</onclick><onclick>Action(Select)</onclick>', '60', '9202', 'play'))
    o.append(button(9202, 1358, 232, '$LOCALIZE[264]', '<onclick>RunScript(script.aeon.helper,record,$ESCINFO[Container(50).ListItem.ChannelNumberLabel],$ESCINFO[Container(50).ListItem.ChannelName])</onclick>', '9201', '9203', 'rec'))
    o.append(button(9203, 1591, 232, '$LOCALIZE[19069]', '<onclick>ActivateWindow(TVGuide)</onclick>', '9202', 'noop'))
    o.append('<control type="image"><left>1186</left><top>994</top><width>22</width><height>22</height><aspectratio>keep</aspectratio>'
             '<texture colordiffuse="ffffffff">aeon/icons/play.png</texture></control>')
    o.append('<control type="image"><left>1404</left><top>998</top><width>14</width><height>14</height>'
             '<texture colordiffuse="ffe5484d">fg/circle.png</texture></control>')
    o.append('</control>')
    o.append('\n\t\t</definition>\n\t</include>\n')
    return ''.join(o)


def main():
    s = io.open(FU, encoding='utf-8').read()
    if MARK not in s:
        if '<include name="FGS_PVRChannels">' in s:          # an older build: out first
            a = s.index('<include name="FGS_PVRChannels">')
            e = s.index('</include>\n', s.index('</definition>', a)) + len('</include>\n')
            s = s[:a] + s[e:].lstrip('\t')
        i = s.index('<include name="FG_PVRChannels">')
        s = s[:i] + page().lstrip('\t') + '\t' + s[i:]
        io.open(FU, 'w', encoding='utf-8', newline='\n').write(s)
        print('fgschannels: Includes_Fused.xml')
    w = io.open(WIN, encoding='utf-8').read()
    old = '<include condition="Skin.HasSetting(aeon.fglass)">FG_PVRChannels</include>'
    if old in w:
        w = w.replace(old, '<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_PVRChannels</include>'
                      '<include condition="$EXP[FGS]">FGS_PVRChannels</include>')
        io.open(WIN, 'w', encoding='utf-8', newline='\n').write(w)
        print('fgschannels: MyPVRChannels.xml')


if __name__ == '__main__':
    main()
