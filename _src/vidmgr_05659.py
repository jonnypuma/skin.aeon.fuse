# -*- coding: utf-8 -*-
"""0.56.59 vidmgr: Kodi's versions / extras manager (DialogVideoManager) in Aeon, Aeon Glass and Fused Glass, on
Fusion's layout (VidMgr_PageFGS): the film's backdrop, its logo (or title), the count and the focused version, one
card per version (its picture, name, file, the Default badge), the actions in a row under them and the file path.
The user, 2026-11-29: "go ahead and create them" (they used the generic dialog).
- Aeon: the palette - a ground with the backdrop faint, square x_panel cards (the focused one framed white), the
  Default badge in the box accent, the actions as flush cells on a deep band (white bar, dark ink when focused).
- Aeon Glass: hard-edged frosted cards (AG_Card), the focused one lit (the frosted rectangle) and framed, the actions
  frosted when focused with white text.
- Fused Glass: rounded frosted cards (r20, edge, soft shadow when focused, white ring), the Default badge a gold pill,
  the actions as pills (white when focused, dark ink).
Kodi's ids as in the other pages: heading 2, list 50 in group 100, actions 21-28 in grouplist 101.
Writes 1080i/Includes_VidMgr.xml, registers it and switches DialogVideoManager.xml. Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
OUT = os.path.join(D, 'Includes_VidMgr.xml')
MARK = '<!-- 0.56.59 vidmgr -->'
ACTIONS = [(21, '$LOCALIZE[208]', 'true'), (22, '$LOCALIZE[40014]', 'Window.IsVisible(managevideoversions)'),
           (23, '$LOCALIZE[40015]', 'Window.IsVisible(managevideoextras)'), (27, '$LOCALIZE[13511]', 'true'),
           (24, '$LOCALIZE[40004]', 'Window.IsVisible(managevideoversions)'), (28, '$LOCALIZE[118]', 'Window.IsVisible(managevideoextras)'),
           (26, '$LOCALIZE[15015]', 'true'), (25, '$LOCALIZE[40023]', 'Window.IsVisible(managevideoversions)')]
CW, CH, CG = 545, 520, 32           # card width, height, gap
FANART = ('<control type="image"><left>%d</left><top>0</top><width>%d</width><height>200</height><aspectratio scalediffuse="false">scale</aspectratio>'
          '<texture background="true"%s>%s</texture><visible>%s</visible></control>')


def img(x, y, w, h, col, tex='common/white.png', extra='', border=None):
    b = ' border="%d"' % border if border else ''
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texture%s colordiffuse="%s">%s</texture>%s</control>'
            % (x, y, w, h, b, col, tex, extra))


def lab(x, y, w, h, text, font, col, align='left', extra=''):
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align><aligny>center</aligny>'
            '<font>%s</font><textcolor>%s</textcolor><label>%s</label>%s</control>' % (x, y, w, h, align, font, col, text, extra))


def art(mask=''):
    m = ' diffuse="%s"' % mask if mask else ''
    return (FANART % (0, CW, m, '$INFO[ListItem.Art(fanart)]', '!String.IsEmpty(ListItem.Art(fanart))') +
            FANART % (0, CW, m, '$INFO[Window(Home).Property(aeon.vm.fanart)]', 'String.IsEmpty(ListItem.Art(fanart))') +
            '<control type="image"><left>0</left><top>80</top><width>%d</width><height>120</height><texture>fg/fgs_vi_b.png</texture></control>' % CW)


def card_text(badge):
    return (lab(24, 140, 340, 50, '[UPPERCASE]$INFO[ListItem.Label][/UPPERCASE]', 'st_ui_30_semibold', 'ffffffff') +
            '<control type="group"><visible>ListItem.IsSelected</visible>%s</control>' % badge +
            '<control type="textbox"><left>24</left><top>222</top><width>%d</width><height>240</height><font>st_small_20</font>'
            '<textcolor>b3ffffff</textcolor><label>$INFO[ListItem.FileName]</label></control>' % (CW - 48) +
            img(24, 470, CW - 48, 1, '14ffffff'))


def card(look, focused):
    f = 'Control.HasFocus(50)'
    if look == 'aeon':
        badge = img(CW - 24 - 146, 18, 146, 34, '$VAR[Aeon_BoxAccent]') + lab(CW - 24 - 146, 18, 146, 34, '[UPPERCASE]$LOCALIZE[571][/UPPERCASE]', 'st_cap_14', 'ffffffff', 'center')
        o = img(0, 0, CW, CH, 'x_raised' if focused else 'x_panel') + art() + card_text(badge)
        if focused:
            o += img(-6, -6, CW + 12, CH + 12, 'aeon_white', 'common/aeon_outline_sq.png', '<visible>%s</visible>' % f, border=8)
        return o
    if look == 'glass':
        badge = (img(CW - 24 - 146, 18, 146, 34, 'a6000000') + img(CW - 24 - 146, 18, 146, 34, 'ffffffff', 'common/aeon_row_glass.png')
                 + lab(CW - 24 - 146, 18, 146, 34, '[UPPERCASE]$LOCALIZE[571][/UPPERCASE]', 'st_cap_14', 'ffffffff', 'center'))
        o = ('<control type="group"><left>0</left><top>0</top><width>%d</width><height>%d</height><include>AG_CardDense</include></control>' % (CW, CH)
             + art() + card_text(badge))
        if focused:
            o = (o.replace('<include>AG_CardDense</include></control>', '<include>AG_CardDense</include></control>' +
                           img(0, 0, CW, CH, '66ffffff', 'common/aeon_row_glass.png', '<visible>%s</visible>' % f), 1)
                 + img(-3, -3, CW + 6, CH + 6, 'ddffffff', 'common/aeon_outline_sq.png', '<visible>%s</visible>' % f, border=8))
        return o
    badge = img(CW - 24 - 146, 18, 146, 34, 'fg_mark', 'fg/r16.png', border=16) + lab(CW - 24 - 146, 18, 146, 34, '[UPPERCASE]$LOCALIZE[571][/UPPERCASE]', 'st_cap_14', 'ff000000', 'center')
    o = ''
    if focused:
        o += img(-40, -34, CW + 80, CH + 80, '$VAR[FG_PanelSh_99]', '$VAR[FG_Sh_sho28]', '<visible>%s</visible>' % f, border=68)
    o += (img(0, 0, CW, CH, '$VAR[FG_Frost]', 'fg/r20.png', border=20) + art('fg/m545x200t.png') + card_text(badge) +
          img(0, 0, CW, CH, '$VAR[FG_Edge]', 'fg/e20.png', border=20))
    if focused:
        o += img(0, 0, CW, CH, 'ffffffff', 'fg/ring20.png', '<visible>%s</visible>' % f, border=23).replace('<left>0</left><top>0</top><width>%d</width><height>%d</height><texture border="23" colordiffuse="ffffffff">fg/ring20.png' % (CW, CH),
                                                                                                           '<left>-3</left><top>-3</top><width>%d</width><height>%d</height><texture border="23" colordiffuse="ffffffff">fg/ring20.png' % (CW + 6, CH + 6))
    return o


def action(look, cid, label, vis):
    w = 212
    nav = '<onup condition="Integer.IsGreater(Container(50).NumItems,0)">50</onup><ondown>noop</ondown>'
    if look == 'aeon':
        tex = ('<texturefocus colordiffuse="aeon_white">common/white.png</texturefocus><texturenofocus />'
               '<textcolor>f0ffffff</textcolor><focusedcolor>aeon_onbar</focusedcolor>')
        sep = img(w - 1, 18, 1, 36, '22ffffff')
        h = 72
    elif look == 'glass':
        tex = ('<texturefocus colordiffuse="ffffffff">common/aeon_row_glass.png</texturefocus><texturenofocus />'
               '<textcolor>ccffffff</textcolor><focusedcolor>ffffffff</focusedcolor>')
        sep = img(w - 1, 18, 1, 36, '26ffffff')
        h = 72
    else:
        tex = ('<texturefocus border="28" colordiffuse="ffffffff">fg/r28.png</texturefocus><texturenofocus border="28" colordiffuse="1fffffff">fg/r28.png</texturenofocus>'
               '<textcolor>ffffffff</textcolor><focusedcolor>fg_ink</focusedcolor>')
        sep = ''
        h = 56
    return ('<control type="group"><width>%d</width><height>%d</height><visible>%s</visible>'
            '<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height><font>st_ui_22_semibold</font>'
            '<disabledcolor>44ffffff</disabledcolor><align>center</align><aligny>center</aligny><label>%s</label>%s%s</control>%s</control>'
            % (w if look != 'fused' else w + 12, h, vis, cid, w, h, label, tex, nav, sep))


def page(look):
    o = []
    # backdrop
    if look == 'aeon':
        o.append(img(0, 0, 1920, 1080, 'x_ground'))
        o.append('<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><aspectratio>scale</aspectratio><fadetime>300</fadetime>'
                 '<texture background="true" colordiffuse="40ffffff">$INFO[Container(50).ListItem.Art(fanart)]</texture></control>')
        o.append(img(0, 0, 1920, 1080, 'b3000000', 'fg/fgs_vi_b.png'))
    else:
        o.append(img(0, 0, 1920, 1080, 'ff08090c'))
        o.append('<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><aspectratio>scale</aspectratio><fadetime>300</fadetime>'
                 '<texture background="true">$INFO[Container(50).ListItem.Art(fanart)]</texture></control>')
        o.append(img(0, 0, 1920, 1080, 'ffffffff', 'fg/fgs_vi_b.png'))
        o.append(img(0, 0, 1920, 1080, 'b008090c'))
    # heading
    o.append('<control type="grouplist"><left>60</left><top>44</top><width>1500</width><height>48</height><orientation>horizontal</orientation><itemgap>14</itemgap>'
             '<usecontrolcoords>true</usecontrolcoords>'
             '<control type="label"><width>auto</width><height>48</height><aligny>center</aligny><font>st_ui_28</font><textcolor>$VAR[Aeon_MenuLeadCol]</textcolor>'
             '<label>[UPPERCASE]$LOCALIZE[20338][/UPPERCASE]</label></control>'
             '<control type="label" id="2"><width>auto</width><height>48</height><aligny>center</aligny><font>st_ui_28_bold</font><textcolor>ffffffff</textcolor></control>'
             '</control><include>Aeon_ClockBox</include>')
    # logo or title, count and the focused version
    o.append('<control type="image"><left>120</left><top>130</top><width>760</width><height>100</height><aspectratio align="left" aligny="center">keep</aspectratio>'
             '<texture background="true">$INFO[Container(50).ListItem.Art(clearlogo)]</texture></control>')
    o.append(lab(120, 130, 1700, 100, '[UPPERCASE]$INFO[Window(Home).Property(aeon.vm.title)][/UPPERCASE]', 'st_display_52', 'ffffffff',
                 extra='<visible>String.IsEmpty(Container(50).ListItem.Art(clearlogo))</visible>'))
    if look == 'aeon':
        o.append(img(120, 246, 64, 32, '$VAR[Aeon_BoxAccent]') + lab(120, 246, 64, 32, '$INFO[Container(50).NumItems]', 'st_ui_22_semibold', 'ffffffff', 'center')
                 + lab(200, 240, 1600, 44, '$INFO[Container(50).ListItem.Label]', 'st_ui_24', 'b8ffffff'))
    else:
        o.append(lab(120, 240, 1700, 40, '$INFO[Container(50).NumItems]  ·  $INFO[Container(50).ListItem.Label]', 'st_ui_24', 'b8ffffff'))
    # the cards
    o.append('<control type="group" id="100"><control type="list" id="50"><left>120</left><top>310</top><width>1700</width><height>%d</height>'
             '<orientation>horizontal</orientation><onup>noop</onup><ondown>101</ondown><onleft>noop</onleft><onright>noop</onright>'
             '<scrolltime tween="cubic" easing="out">220</scrolltime>'
             '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s</focusedlayout></control></control>'
             % (CH + 20, CW + CG, CH + 20, card(look, False), CW + CG, CH + 20, card(look, True)))
    # the actions
    acts = ''.join(action(look, *a) for a in ACTIONS)
    if look in ('aeon', 'glass'):
        o.append(img(120, 878, 1700, 72, 'x_deep' if look == 'aeon' else '40000000'))
        if look == 'glass':
            o.append(img(120, 878, 1700, 1, '33ffffff') + img(120, 949, 1700, 1, '1affffff'))
        o.append('<control type="grouplist" id="101"><left>120</left><top>878</top><width>1700</width><height>72</height><orientation>horizontal</orientation>'
                 '<itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords><onup condition="Integer.IsGreater(Container(50).NumItems,0)">50</onup>'
                 '<ondown>noop</ondown><onleft>noop</onleft><onright>noop</onright>%s</control>' % acts)
    else:
        o.append('<control type="grouplist" id="101"><left>120</left><top>886</top><width>1700</width><height>56</height><orientation>horizontal</orientation>'
                 '<itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords><onup condition="Integer.IsGreater(Container(50).NumItems,0)">50</onup>'
                 '<ondown>noop</ondown><onleft>noop</onleft><onright>noop</onright>%s</control>' % acts)
    o.append(lab(120, 970, 1700, 40, '$INFO[Container(50).ListItem.FileNameAndPath]', 'st_small_20', '73ffffff', extra='<scroll>true</scroll>'))
    return ''.join(o)


NAMES = {'aeon': 'VidMgr_PageAeon', 'glass': 'VidMgr_PageAG', 'fused': 'VidMgr_PageFG'}
out = ['<?xml version="1.0" encoding="UTF-8"?>', '<!-- GENERATED by _src/vidmgr_05659.py: the versions / extras manager in Aeon, Aeon Glass, Fused Glass. -->', '<includes>']
for look, name in NAMES.items():
    out.append('\t<include name="%s">%s</include>' % (name, page(look)))
out.append('</includes>\n')
io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))

p = os.path.join(D, 'Includes.xml')
s = io.open(p, encoding='utf-8').read()
if 'Includes_VidMgr.xml' not in s:
    s = s.replace('</includes>', '\t<include file="Includes_VidMgr.xml"/>\n</includes>', 1)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
p = os.path.join(D, 'DialogVideoManager.xml')
s = io.open(p, encoding='utf-8').read()
old = '<include condition="!$EXP[FGS]">VidMgr_PageClassic</include>'
if old in s:
    s = s.replace(old, '<include condition="!$EXP[Aeon_VGlass]">VidMgr_PageAeon</include>' + MARK + '\n'
                       '\t\t<include condition="$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]">VidMgr_PageAG</include>\n'
                       '\t\t<include condition="$EXP[Aeon_FGlass] + !$EXP[FGS]">VidMgr_PageFG</include>')
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok', os.path.getsize(OUT))
