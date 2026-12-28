# -*- coding: utf-8 -*-
"""0.59.0 The rating card (window 1181): after a film or the last episode of a season the helper (ratecard.py, 0.3.149)
opens it over whatever window is up; the user's own rating, 1 to 10 stars. The user, 2026-12-21, from the ideas list:
"do 1 and 6".

- One card per look at the Up next card's place (upnext_05659.py): Aeon and Aeon Glass 700 x 324 at 1120,684, hard
  edges, flush bands (head, picture + title, ten 70 px star cells, one full-width button); Fused Glass and Fusion
  668 x 316 at 1132,692, rounded, star cells 62 x 56.
- Opens on the button ("Not now"), so an OK pressed too late rates nothing. Up, Left or Right goes to the stars, to
  star 7 first and then to the last one used. A star in focus fills every star up to it and shows "7 / 10"; OK saves
  (RunScript rate,N), the card says Saved and closes after 2 s; until then another star corrects it.
- Closes by itself 20 s after the last move (alarm aeonrate).
- Focus as in the skin's rule: Aeon white cell + dark ink, Aeon Glass frosted rectangle + white, Fused Glass white
  tile + dark ink, Fusion Edge + Frost tinted $VAR[FGS_FocusTint] + white. Stars up to the focus are gold. Fused Glass
  and Fusion are two includes: a button's texture file name takes no $VAR (only its colour does), so with one shared
  card neither had a focus bar (seen on the box 2026-12-21).
- Settings row 9895 "Rating card at the end" on the Player page after Cinema mode (aeon.ratecard.off = off).
- 0.59.1: also for the song playing, opened from the music controls (type song): it opens on the stars, on the rating
  the song has, and its button says Close.
Order: strings_0590_rate.py, ratecard_0590.py, changedmarks_0573.py, ok_only.py, press_0582.py. Repeatable."""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', '1080i')
sys.path.insert(0, HERE)
import settings_rows as sr                      # noqa: E402

ROW, AFTER, TOGGLE, LIST = 9895, 9539, 9538, 9784
S_FILM, S_SEASON, S_NOT, S_ROW, H_ROW, S_SONG = 32929, 32930, 32931, 32932, 32933, 32934
P = 'Window(Home).Property(aeon.rate.%s)'
SAVED = '!String.IsEmpty(%s)' % (P % 'saved')
SONG = 'String.IsEqual(%s,song)' % (P % 'type')
GOLD = 'fff2c94c'
STAR = 'aeon/icons/star.png'
FIRST = 107


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, t):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='\n').write(t)


def img(x, y, w, h, col, tex='common/white.png', border='', extra='', attr=''):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s<texture%s colordiffuse="%s"%s>%s</texture></control>'
            % (x, y, w, h, extra, ' border="%s"' % border if border else '', col, attr, tex))


def lab(x, y, w, h, text, font, col, align='left', extra='', aligny='center'):
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align><aligny>%s</aligny>'
            '<font>%s</font><textcolor>%s</textcolor>%s<label>%s</label></control>' % (x, y, w, h, align, aligny, font, col, extra, text))


KEEP = '<onfocus>CancelAlarm(aeonrate,silent)</onfocus><onfocus>AlarmClock(aeonrate,Dialog.Close(1181),00:20,silent)</onfocus>'


def stars(x0, y, cw, ch, size, look):
    """ten buttons 101-110 and their stars; look: aeon, ag, fg, fgs"""
    tex = {'aeon': '<texturefocus colordiffuse="aeon_white">common/white.png</texturefocus><texturenofocus/>',
           'ag': '<texturefocus colordiffuse="ffffffff">common/aeon_row_glass.png</texturefocus><texturenofocus/>',
           'fg': '<texturefocus border="16" colordiffuse="ffffffff">fg/r16.png</texturefocus><texturenofocus/>',
           'fgs': '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus><texturenofocus/>'}[look]
    ink = {'aeon': 'aeon_onbar', 'ag': GOLD, 'fg': 'fg_ink', 'fgs': GOLD}[look]
    o = []
    for n in range(1, 11):
        x = x0 + (n - 1) * cw
        here = 'Control.HasFocus(%d)' % (100 + n)
        o.append('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label></label>%s'
                 '<onfocus>SetProperty(aeon.rate.at,%d,home)</onfocus>%s'
                 '<onclick>SetProperty(aeon.rate.saved,%d,home)</onclick><onclick>RunScript(script.aeon.helper,rate,%d)</onclick>'
                 '<onclick>CancelAlarm(aeonrate,silent)</onclick><onclick>AlarmClock(aeonrate,Dialog.Close(1181),00:02,silent)</onclick>'
                 '<onleft>%d</onleft><onright>%d</onright><onup>noop</onup><ondown>11</ondown></control>'
                 % (100 + n, x, y, cw, ch, tex, 100 + n, KEEP, n, n, 100 + (n - 1 or 10), 100 + (n % 10 + 1)))
        sx, sy = x + (cw - size) // 2, y + (ch - size) // 2
        o.append(img(sx, sy, size, size, '38ffffff', STAR, extra='<visible>!$EXP[RC_Upto_%d]</visible>' % n))
        o.append(img(sx, sy, size, size, GOLD, STAR, extra='<visible>$EXP[RC_Upto_%d] + !%s</visible>' % (n, here)))
        o.append(img(sx, sy, size, size, ink, STAR, extra='<visible>%s</visible>'
                     '<animation type="Visible" condition="!Skin.HasSetting(aeon.reducemotion)"><effect type="zoom" start="80" end="100" center="auto" time="140" tween="cubic" easing="out"/></animation>' % here))
    return '\n'.join(o)


TO_STARS = 'SetFocus($INFO[%s])' % (P % 'at')


def button(x, y, w, h, tex, font, caps, extra=''):
    label = '$VAR[RC_Button]'
    if caps:
        label = '[UPPERCASE]%s[/UPPERCASE]' % label
    return ('<control type="button" id="11"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label>%s</label><font>%s</font>'
            '<align>center</align><aligny>center</aligny>%s%s%s<onclick>Dialog.Close(1181)</onclick>'
            '<onup>%s</onup><onleft>%s</onleft><onright>%s</onright><ondown>noop</ondown></control>'
            % (x, y, w, h, label, font, tex, extra, KEEP, TO_STARS, TO_STARS, TO_STARS))


OPEN = ('<animation type="WindowOpen" condition="!Skin.HasSetting(aeon.reducemotion)"><effect type="slide" start="140,0" end="0,0" time="300" tween="cubic" easing="out"/>'
        '<effect type="fade" start="0" end="100" time="200"/></animation>\n'
        '<animation type="WindowClose"><effect type="fade" start="100" end="0" time="200"/></animation>')
THUMB = '$INFO[%s]' % (P % 'thumb')
TITLE = '$INFO[%s]' % (P % 'title')
SUB = '$INFO[%s]' % (P % 'sub')


def hard(ag):
    """Aeon / Aeon Glass: flush bands, hard edges"""
    w, head, body, row, foot = 700, 72, 108, 72, 72
    h = head + body + row + foot
    y2, y3 = head + body, head + body + row
    if ag:
        tex = ('<texturefocus colordiffuse="ffffffff">common/aeon_row_glass.png</texturefocus><texturenofocus/>'
               '<textcolor>ccffffff</textcolor><focusedcolor>ffffffff</focusedcolor>')
    else:
        tex = ('<texturefocus colordiffuse="aeon_white">common/white.png</texturefocus><texturenofocus colordiffuse="x_raised">common/white.png</texturenofocus>'
               '<textcolor>f0ffffff</textcolor><focusedcolor>aeon_onbar</focusedcolor>')
    return '\n'.join([
        '<control type="group"><left>1120</left><top>%d</top><width>%d</width><height>%d</height>' % (1008 - h, w, h), OPEN,
        '<control type="group"><left>0</left><top>0</top><width>%d</width><height>%d</height><include>%s</include></control>'
        % (w, h, 'AG_CardDense' if ag else 'AG_Card'),
        img(0, 0, w, head, '50000000' if ag else '$VAR[Aeon_BoxAccent]'),
        lab(24, 0, 430, head, '[UPPERCASE]$VAR[RC_Head][/UPPERCASE]', 'pl_cap_20', 'ffffffff'),
        lab(w - 24 - 220, 0, 220, head, '$VAR[RC_Value]', 'pl_ui_24_bold', 'ffffffff', 'right'),
        img(0, head, 192, body, 'ff000000'),
        '<control type="image"><left>0</left><top>%d</top><width>192</width><height>%d</height><aspectratio>scale</aspectratio><texture background="true">%s</texture></control>' % (head, body, THUMB),
        lab(216, head + 14, w - 240, 48, TITLE, 'pl_ui_24_bold', 'ffffffff', extra='<scroll>true</scroll>'),
        lab(216, head + 62, w - 240, 30, SUB, 'pl_small_20_semibold', 'b3ffffff'),
        img(0, y2, w, row, '38000000' if ag else 'x_deep'),
        stars(0, y2, 70, row, 52, 'ag' if ag else 'aeon'),
        img(0, y3, w, 1, '30ffffff' if ag else 'x_line'),
        button(0, y3, w, foot, tex, 'pl_cap_20', True),
        '</control>'])


def fused(fusion):
    w, h = 668, 316
    tex = ('<textcolor>ffffffff</textcolor>%s' % (
        '<focusedcolor>ffffffff</focusedcolor><texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>' if fusion else
        '<focusedcolor>fg_ink</focusedcolor><texturefocus border="24" colordiffuse="ffffffff">fg/r24.png</texturefocus>') +
           ('<texturenofocus colordiffuse="24ffffff">common/white.png</texturenofocus>' if fusion else   # square, as its focus bar
            '<texturenofocus border="24" colordiffuse="24ffffff">fg/r24.png</texturenofocus>'))
    return '\n'.join([
        '<control type="group"><left>1132</left><top>%d</top><width>%d</width><height>%d</height>' % (1008 - h, w, h), OPEN,
        img(-40, -40, w + 80, h + 80, '$VAR[FG_PanelSh_8c]', '$VAR[FG_Sh_sho28]', '68'),
        img(0, 0, w, h, 'b30b0c10', 'fg/r28.png', '28'),
        img(0, 0, w, h, '$VAR[FG_MenuFill]', 'fg/r28.png', '28'),
        img(0, 0, w, h, '$VAR[FG_Edge]', 'fg/e28.png', '28'),
        '<control type="image"><left>24</left><top>24</top><width>240</width><height>135</height><aspectratio scalediffuse="false">scale</aspectratio><texture background="true" diffuse="fg/m240x135.png">%s</texture></control>' % THUMB,
        lab(288, 24, 356, 24, '[UPPERCASE]$VAR[RC_Head][/UPPERCASE]', 'pl_cap_16', 'a3ffffff'),
        '<control type="label"><left>288</left><top>54</top><width>356</width><height>66</height><aligny>top</aligny><font>pl_ui_24_bold</font><textcolor>ffffffff</textcolor><wrapmultiline>true</wrapmultiline><label>%s</label></control>' % TITLE,
        lab(288, 130, 356, 28, SUB, 'pl_small_20_semibold', 'b3ffffff'),
        stars(24, 176, 62, 56, 48, 'fgs' if fusion else 'fg'),
        lab(28, 248, 300, 48, '$VAR[RC_Value]', 'pl_ui_24_bold', 'ffffffff'),
        '<control type="grouplist"><left>344</left><top>248</top><width>300</width><height>48</height><orientation>horizontal</orientation><align>right</align><usecontrolcoords>true</usecontrolcoords>'
        # a horizontal grouplist takes Left and Right from its buttons, so the way to the stars is on the list itself
        '<onleft>%s</onleft><onright>%s</onright>' % (TO_STARS, TO_STARS),
        button(0, 0, 0, 48, tex, 'pl_ui_22_semibold', False, '<textoffsetx>26</textoffsetx>')
        .replace('<width>0</width>', '<width min="130" max="300">auto</width>'),
        '</control>',
        '</control>'])


def variables():
    o = []
    for n in range(1, 11):
        o.append('\t<expression name="RC_Upto_%d">%s</expression>' % (n, ' | '.join('Control.HasFocus(%d)' % (100 + k) for k in range(n, 11))))
    o.append('\t<variable name="RC_Head"><value condition="String.IsEqual(%s,season)">$ADDON[skin.aeon.fuse %d]</value><value condition="%s">$ADDON[skin.aeon.fuse %d]</value><value>$ADDON[skin.aeon.fuse %d]</value></variable>'
             % (P % 'type', S_SEASON, SONG, S_SONG, S_FILM))
    o.append('\t<variable name="RC_Value">\n\t\t<value condition="%s">$ADDON[skin.aeon.fuse 32837]  ·  $INFO[%s] / 10</value>\n%s\n\t</variable>'
             % (SAVED, P % 'saved', '\n'.join('\t\t<value condition="Control.HasFocus(%d)">%d / 10</value>' % (100 + n, n) for n in range(1, 11))))
    o.append('\t<variable name="RC_Button"><value condition="%s | %s">$LOCALIZE[15067]</value><value>$ADDON[skin.aeon.fuse %d]</value></variable>' % (SAVED, SONG, S_NOT))
    return '\n'.join(o)


def window():
    wr('Includes_Rate.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<!-- GENERATED by _src/ratecard_0590.py: the rating card of window 1181, one per look. -->\n<includes>\n'
       '%s\n\t<include name="RC_CardFG">\n%s\n\t</include>\n\t<include name="RC_CardFGS">\n%s\n\t</include>\n\t<include name="RC_CardAG">\n%s\n\t</include>\n\t<include name="RC_CardAeon">\n%s\n\t</include>\n</includes>\n'
       % (variables(), fused(False), fused(True), hard(True), hard(False)))
    wr('Custom_1181_Rate.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<!-- GENERATED by _src/ratecard_0590.py (0.59.0): the rating card after a film or a season. The helper (ratecard.py) fills
     Window(Home) aeon.rate.type / dbid / title / sub / thumb and opens it. -->
<window type="dialog" id="1181">
	<zorder>2</zorder>
	<defaultcontrol always="true">11</defaultcontrol>
	<onload>ClearProperty(aeon.rate.saved,home)</onload>
	<onload condition="!%s">SetProperty(aeon.rate.at,%d,home)</onload>
	<onload condition="%s">%s</onload>
	<onload>CancelAlarm(aeonrate,silent)</onload>
	<onload>AlarmClock(aeonrate,Dialog.Close(1181),00:20,silent)</onload>
	<onunload>CancelAlarm(aeonrate,silent)</onunload>
	<controls>
		<control type="image"><left>-40</left><top>-40</top><width>2000</width><height>1160</height><texture colordiffuse="66000000">common/white.png</texture>
			<animation type="WindowOpen"><effect type="fade" start="0" end="100" time="250"/></animation><animation type="WindowClose"><effect type="fade" start="100" end="0" time="200"/></animation></control>
		<include condition="$EXP[Aeon_FGlass] + !$EXP[FGS]">RC_CardFG</include>
		<include condition="$EXP[Aeon_FGlass] + $EXP[FGS]">RC_CardFGS</include>
		<include condition="$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]">RC_CardAG</include>
		<include condition="!$EXP[Aeon_VGlass]">RC_CardAeon</include>
	</controls>
</window>
''' % (SONG, 100 + 7, SONG, TO_STARS))
    t = rd('Includes.xml')
    if 'Includes_Rate.xml' not in t:
        k = t.index('\t<include file="Includes_UpNext.xml"/>\n')
        t = t[:k] + '\t<include file="Includes_Rate.xml"/>\n' + t[k:]
        wr('Includes.xml', t)


def settings():
    t = rd('SkinSettings.xml')
    try:
        s, e = sr.item_span(t, ROW)
        t = t[:s].rstrip(' \t') .rstrip('\n') + t[e:]
    except ValueError:
        pass
    item = sr.clone(t, TOGGLE, ROW)
    item = item.replace('<!-- row %d -->' % ROW, '<!-- row %d (ratecard_0590) -->' % ROW)
    for old, new in (('$LOCALIZE[31875]', '$ADDON[skin.aeon.fuse %d]' % S_ROW), ('aeon.osd.noflags', 'aeon.ratecard.off'), ('aeon/icons/flag.png', STAR)):
        assert old in item, old
        item = item.replace(old, new)
    t = sr.insert_after(t, AFTER, item)
    t = sr.set_item_visible(t, ROW, None)
    t = sr.renav(t, LIST)
    wr('SkinSettings.xml', t)
    wr('Includes_Settings.xml', sr.add_help(rd('Includes_Settings.xml'), ROW, H_ROW))


if __name__ == '__main__':
    window()
    if '--window' not in sys.argv:       # the settings row needs changedmarks, ok_only and press after it
        settings()
    print('window 1181, row %d after %d' % (ROW, AFTER))
