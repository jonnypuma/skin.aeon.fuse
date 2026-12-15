# -*- coding: utf-8 -*-
"""0.58.11 Fused Glass OSD audio / subtitle settings in the Fusion layout (reference canvas, board 4 rows Audio settings
and Subtitle settings, the user's notes on the Fused Glass column: "please change to the audio settings design and
layoung (offset etc) we use for fusion, but in Fused Glass style of course").

Dlg_SettingsPanel (Includes_Settings.xml), Fused Glass theme only (the Fused Glass style draws FGS_SettingsPanel; the
other looks keep theirs), audio and subtitle tabs only (the video tab keeps its heading and list):
- the heading, its flag and its rule give way to an offset card (r16, 12 px inside the r28 panel, concentric): the
  offset's name, its value in gold, the +-0.5 s ruler with the marker (helper aeon.off.ranges / aeon.off.val, the same
  facts the Fusion card reads) and the note that used to sit under the buttons;
- under it the streams as cards with round flags, language and codec (helper ?info=audiostreams / substreams, ids
  9311 / 9310 as in Fusion, so the helper rings the one in use and opens the row on it; OK switches: setaudio /
  setsub), the focused card ringed (fg/ring12);
- the option list follows below the cards, the buttons at the foot of the panel; Up from the list reaches the cards,
  Up from the cards the tabs.
Repeatable (mark fgosdpanel_05811)."""
import io
import os

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '1080i')
P = os.path.join(D, 'Includes_Settings.xml')
MARK = 'fgosdpanel_05811'
X = 1200                        # dlg_panel_x: the panel group's left; everything below is drawn relative to it
TAB = 'FG_OsdOffsetTab'
LOAD = 'Skin.HasSetting(aeon.fglass) + [Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)]'

# rows of the panel (screen y); text column 1232..1848, card 1196..1884
CARD_T, CARD_H = 124, 250
CARDS_T = 386
RULE_T = 484
LIST_T, LIST_H = 490, 456
BTN_T = 966
COL_L, COL_W = 1232, 616


def img(x, y, w, h, tex, col, border='', vis=''):
    b = ' border="%s"' % border if border else ''
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture%s colordiffuse="%s">%s</texture>%s</control>' % (x - X, y, w, h, b, col, tex, v))


def label(x, y, w, h, text, font, col, align='left', vis='', extra=''):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align>'
            '<aligny>center</aligny><font>%s</font><textcolor>%s</textcolor><label>%s</label>%s%s</control>'
            % (x - X, y, w, h, align, font, col, text, extra, v))


def ruler():
    out = [img(1196, CARD_T, 688, CARD_H, 'fg/r16.png', '14ffffff', '16'),
           img(1196, CARD_T, 688, CARD_H, 'fg/e16.png', '24ffffff', '16'),
           label(COL_L, CARD_T + 14, 330, 50, '$LOCALIZE[297]', 'st_ui_24_bold', 'ffffffff', vis='Window.IsActive(osdaudiosettings)'),
           label(COL_L, CARD_T + 14, 330, 50, '$LOCALIZE[22006]', 'st_ui_24_bold', 'ffffffff', vis='Window.IsActive(osdsubtitlesettings)'),
           label(COL_L + COL_W - 310, CARD_T + 8, 310, 60, '$INFO[Window(Home).Property(aeon.off.val)]', 'st_display_40', 'fg_mark', 'right'),
           img(COL_L, CARD_T + 126, COL_W, 2, 'common/white.png', '4dffffff')]
    for i in range(21):
        x = COL_L + round(i * (COL_W - 2) / 20.0)
        if i % 5 == 0:
            out.append(img(x, CARD_T + 109, 2, 34, 'common/white.png', '99ffffff'))
        else:
            out.append(img(x, CARD_T + 115, 2, 22, 'common/white.png', '59ffffff'))
    mid = COL_L + (COL_W - 2) // 2
    out.append(img(mid, CARD_T + 92, 3, 70, 'common/white.png', 'ffffffff'))
    out.append('<control type="ranges"><left>%d</left><top>%d</top><width>%d</width><height>86</height><texturebg></texturebg>'
               '<lefttexture /><righttexture /><midtexture colordiffuse="fg_mark">fg/fgs_offmark.png</midtexture>'
               '<info>Window(Home).Property(aeon.off.ranges)</info></control>' % (COL_L - X, CARD_T + 41, COL_W))
    out.append(label(COL_L, CARD_T + 174, 200, 30, '-0.5 s', 'st_small_20', '8cffffff'))
    out.append(label(COL_L + COL_W - 200, CARD_T + 174, 200, 30, '+0.5 s', 'st_small_20', '8cffffff', 'right'))
    out.append(label(COL_L, CARD_T + 198, COL_W, 50, '$LOCALIZE[31243]', 'st_cap_14', '8cffffff', extra='<wrapmultiline>true</wrapmultiline>'))
    return ''.join(out)


def card(lid, prop, focused):
    cur = 'String.IsEqual(ListItem.Property(index),Window(Home).Property(%s))' % prop
    flag = '$INFO[ListItem.Property(code),resource://resource.images.languageflags.rounded/,.png]'
    out = ('<control type="image"><left>3</left><top>3</top><width>208</width><height>74</height><texture border="12" colordiffuse="14ffffff">fg/r12.png</texture></control>'
           '<control type="image"><left>3</left><top>3</top><width>208</width><height>74</height><texture border="12" colordiffuse="1fffffff">fg/e12.png</texture></control>'
           '<control type="image"><left>3</left><top>3</top><width>208</width><height>74</height><texture border="12" colordiffuse="66000000">fg/r12.png</texture><visible>%s</visible></control>'
           '<control type="image"><left>3</left><top>3</top><width>208</width><height>74</height><texture border="12" colordiffuse="ccffffff">fg/e12.png</texture><visible>%s</visible></control>'
           '<control type="image"><left>16</left><top>20</top><width>40</width><height>40</height><aspectratio>scale</aspectratio><texture background="true">%s</texture></control>'
           '<control type="label"><left>66</left><top>13</top><width>138</width><height>30</height><aligny>center</aligny><font>st_ui_22_semibold</font><textcolor>ffffffff</textcolor><label>$INFO[ListItem.Label]</label></control>'
           '<control type="label"><left>66</left><top>43</top><width>138</width><height>24</height><aligny>center</aligny><font>st_cap_14</font><textcolor>99ffffff</textcolor><label>$INFO[ListItem.Label2]</label></control>'
           % (cur, cur, flag))
    if focused:
        out += ('<control type="image"><left>0</left><top>0</top><width>214</width><height>80</height><texture border="15" colordiffuse="ffffffff">fg/ring12.png</texture>'
                '<visible>Control.HasFocus(%d)</visible></control>' % lid)
    return out


def cards(lid, window, prop, tab, script, content):
    return ('<control type="group"><visible>%s + Window.IsActive(%s)</visible>'
            '<control type="list" id="%d"><left>%d</left><top>%d</top><width>648</width><height>86</height><orientation>horizontal</orientation>'
            '<onup>%d</onup><ondown>5</ondown><onleft>noop</onleft><onright>noop</onright><scrolltime tween="cubic" easing="out">200</scrolltime>'
            '<onclick>RunScript(script.aeon.helper,%s,$INFO[Container(%d).ListItem.Property(index)])</onclick>'
            '<itemlayout width="216" height="86">%s</itemlayout><focusedlayout width="216" height="86">%s</focusedlayout>'
            '<content>%s</content></control></control>'
            % ('$EXP[Aeon_FGlass]', window, lid, 1229 - X, CARDS_T, tab, script, lid, card(lid, prop, False), card(lid, prop, True), content))


def block():
    return ('\t\t\t\t<!-- %s: Fused Glass audio / subtitle tabs in the Fusion layout (_src/fgosdpanel_05811.py) -->\n'
            '\t\t\t\t<control type="group"><visible>$EXP[%s]</visible>%s'
            '<control type="image"><include>Dlg_PanelCol_fg</include><top>%d</top><height>rule_h</height><texture colordiffuse="$VAR[AG_Line]">common/hairline.png</texture></control></control>\n'
            '\t\t\t\t%s\n\t\t\t\t%s\n'
            % (MARK, TAB, ruler(), RULE_T,
               cards(9311, 'osdaudiosettings', 'aeon.strm.aud', 9101, 'setaudio',
                     'plugin://script.aeon.helper/?info=audiostreams&amp;a=$INFO[VideoPlayer.AudioLanguage]$INFO[VideoPlayer.AudioCodec]$INFO[VideoPlayer.AudioChannels]'),
               cards(9310, 'osdsubtitlesettings', 'aeon.strm.sub', 9102, 'setsub',
                     'plugin://script.aeon.helper/?info=substreams&amp;s=$INFO[VideoPlayer.SubtitlesLanguage]')))


def area(top, height):
    return ('<include condition="%s">FG_OsdArea_%s</include><include condition="![%s]">FG_OsdArea_%s</include>'
            % (LOAD, top, LOAD, height))


def patch(s):
    if MARK in s:
        return s
    a = s.index('\t<include name="Dlg_SettingsPanel">')
    b = s.index('<!-- One OSD tab', a)
    blk = s[a:b]

    def rep(old, new, count=1):
        nonlocal blk
        assert blk.count(old) == count, (old[:80], blk.count(old))
        blk = blk.replace(old, new)

    hide = '<visible>!$EXP[%s]</visible>' % TAB
    # the heading, its flag and its rule: not on the Fused Glass audio / subtitle tabs
    rep('<description>heading (Kodi: Audio settings / Subtitle settings / Video settings)</description>',
        '<description>heading (Kodi: Audio settings / Subtitle settings / Video settings)</description>' + hide)
    rep('<control type="grouplist"><include condition="Skin.HasSetting(aeon.fglass)">Dlg_PanelCol_fg</include><include condition="!Skin.HasSetting(aeon.fglass)">Dlg_PanelCol</include><top>134</top>',
        '<control type="grouplist">' + hide + '<include condition="Skin.HasSetting(aeon.fglass)">Dlg_PanelCol_fg</include><include condition="!Skin.HasSetting(aeon.fglass)">Dlg_PanelCol</include><top>134</top>')
    rep('\t\t\t\t\t<top>208</top>\n\t\t\t\t\t<height>rule_h</height>\n',
        '\t\t\t\t\t<top>208</top>\n\t\t\t\t\t<height>rule_h</height>\n\t\t\t\t\t' + hide + '\n')
    # the card, the ruler and the stream cards, before the option list
    g = blk.index('\t\t\t\t<control type="grouplist" id="5">')
    blk = blk[:g] + block() + blk[g:]
    # the option list, its scroll bar and the buttons move down on those tabs
    rep('\t\t\t\t\t<top>209</top>\n\t\t\t\t\t<height>608</height>\n\t\t\t\t\t<itemgap>0</itemgap>',
        '\t\t\t\t\t%s\n\t\t\t\t\t<itemgap>0</itemgap>' % area('off', 'full').replace('FG_OsdArea_off', 'FG_OsdList_off').replace('FG_OsdArea_full', 'FG_OsdList_full'))
    rep('<onup condition="Window.IsActive(osdaudiosettings)">9101</onup>',
        '<onup condition="Window.IsActive(osdaudiosettings) + $EXP[Aeon_FGlass] + Integer.IsGreater(Container(9311).NumItems,0)">9311</onup>'
        '<onup condition="Window.IsActive(osdaudiosettings) + ![$EXP[Aeon_FGlass] + Integer.IsGreater(Container(9311).NumItems,0)]">9101</onup>')
    rep('<onup condition="Window.IsActive(osdsubtitlesettings)">9102</onup>',
        '<onup condition="Window.IsActive(osdsubtitlesettings) + $EXP[Aeon_FGlass] + Integer.IsGreater(Container(9310).NumItems,0)">9310</onup>'
        '<onup condition="Window.IsActive(osdsubtitlesettings) + ![$EXP[Aeon_FGlass] + Integer.IsGreater(Container(9310).NumItems,0)]">9102</onup>')
    rep('\t\t\t\t\t<top>209</top>\n\t\t\t\t\t<width>2</width>\n\t\t\t\t\t<height>608</height>\n',
        '\t\t\t\t\t%s\n\t\t\t\t\t<width>2</width>\n' % area('off', 'full').replace('FG_OsdArea_off', 'FG_OsdList_off').replace('FG_OsdArea_full', 'FG_OsdList_full'))
    rep('\t\t\t\t\t<top>852</top>\n\t\t\t\t\t<height>dlg_btn_h</height>\n',
        '\t\t\t\t\t%s\n\t\t\t\t\t<height>dlg_btn_h</height>\n' % area('off', 'full').replace('FG_OsdArea_off', 'FG_OsdBtn_off').replace('FG_OsdArea_full', 'FG_OsdBtn_full'))
    # the note moved into the card
    rep('<visible>Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)</visible>\n\t\t\t\t</control>\n\t\t\t</control>\n\t\t</control>\n\t</include>',
        '<visible>Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)</visible>\n\t\t\t\t\t' + hide +
        '\n\t\t\t\t</control>\n\t\t\t</control>\n\t\t</control>\n\t</include>')
    defs = ('\t<!-- %s -->\n\t<expression name="%s">%s</expression>\n'
            '\t<include name="FG_OsdList_off"><top>%d</top><height>%d</height></include>\n'
            '\t<include name="FG_OsdList_full"><top>209</top><height>608</height></include>\n'
            '\t<include name="FG_OsdBtn_off"><top>%d</top></include>\n'
            '\t<include name="FG_OsdBtn_full"><top>852</top></include>\n'
            % (MARK, TAB, LOAD, LIST_T, LIST_H, BTN_T))
    return s[:a] + defs + blk + s[b:]


def main():
    raw = io.open(P, encoding='utf-8', newline='').read()
    new = patch(raw)
    if new != raw:
        io.open(P, 'w', encoding='utf-8', newline='').write(new)
    print('fused glass osd panel:', 'changed' if new != raw else 'as is')


if __name__ == '__main__':
    main()
