# -*- coding: utf-8 -*-
"""0.56.59 login: the profile login screen (LoginScreen.xml), two canvas notes (board 14, 2026-11-28).
1. Fused Glass: "avatar outline not rounded": the tile and its focus frame are Fused Glass's rounded r20 / ring20.
2. Aeon: "too one-dimensional looking. needs more of a Aeon style": Aeon gets its own page in the menu styles'
   vocabulary (square flush boxes, palette colours, 72 px rows): a title box in the palette colour (Kodi / Who is
   watching?), a header band beside it naming the focused profile and how many there are, the profiles as square
   x_raised tiles on an x_panel body (the focused one framed white, its name under it), and a foot band with the last
   login and Power as a cell (white bar when focused). Aeon Glass keeps today's page. Kodi's ids: list 52, Power 20.
Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = '0.56.59 login'
R = 72
BOX = '$VAR[Aeon_BoxAccent]'


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, s):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='').write(s)


def img(x, y, w, h, col, tex='common/white.png', extra=''):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texture colordiffuse="%s">%s</texture>%s</control>'
            % (x, y, w, h, col, tex, extra))


def lab(x, y, w, h, text, font, col, align='left', extra=''):
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align><aligny>center</aligny>'
            '<font>%s</font><textcolor>%s</textcolor><label>%s</label>%s</control>' % (x, y, w, h, align, font, col, text, extra))


def aeon_page():
    X0, W = 360, 1200
    TW = 520
    Y0 = 168
    body_y, body_h = Y0 + 2 * R, 6 * R
    foot_y = body_y + body_h
    o = ['\t<!-- %s: Aeon\'s login page -->\n\t<include name="Login_PageAeon">' % MARK,
         '<include>AG_Background</include>',
         '<include content="Aeon_MenuHeader2"><param name="lead" value="$LOCALIZE[31000]"/><param name="label" value="$LOCALIZE[31286]"/></include>',
         '<include>Aeon_ClockBoxAeon</include>',
         # title box + header band
         img(X0, Y0, TW, 2 * R, BOX),
         lab(X0 + 32, Y0 + 22, TW - 64, 30, '[UPPERCASE]$LOCALIZE[31000][/UPPERCASE]', 'cap_20', 'ccffffff'),
         lab(X0 + 32, Y0 + 52, TW - 64, 64, '$LOCALIZE[31286]', 'font37', 'ffffffff'),
         img(X0 + TW, Y0, W - TW, 2 * R, 'x_deep'),
         lab(X0 + TW + 32, Y0 + 22, W - TW - 64, 30, '[UPPERCASE]$LOCALIZE[13200][/UPPERCASE]', 'cap_20', '6cffffff'),
         lab(X0 + TW + 32, Y0 + 22, W - TW - 64, 30, '$INFO[Container(52).CurrentItem]$INFO[Container(52).NumItems, / ,]', 'cap_20', '6cffffff', 'right'),
         lab(X0 + TW + 32, Y0 + 52, W - TW - 64, 64, '$INFO[Container(52).ListItem.Label]', 'font37', 'ffffffff'),
         # body: the profiles
         img(X0, body_y, W, body_h, 'x_panel'),
         ('<control type="fixedlist" id="52"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><orientation>horizontal</orientation>'
          '<focusposition>2</focusposition><movement>2</movement><onup>noop</onup><ondown>20</ondown><onleft>52</onleft><onright>52</onright>'
          '<scrolltime tween="cubic" easing="out">300</scrolltime>' % (X0, body_y, W, body_h)),
         '<itemlayout width="240" height="%d">' % body_h,
         img(24, 48, 192, 192, 'x_raised'),
         '<control type="image"><left>72</left><top>96</top><width>96</width><height>96</height><texture colordiffuse="66ffffff">common/aeon_mi_person.png</texture></control>',
         '<control type="image"><left>24</left><top>48</top><width>192</width><height>192</height><aspectratio>scale</aspectratio><texture background="true" colordiffuse="ff808080">$INFO[ListItem.Icon]</texture></control>',
         lab(8, 256, 224, R, '$INFO[ListItem.Label]', 'ui_24', '99ffffff', 'center'),
         '</itemlayout><focusedlayout width="240" height="%d">' % body_h,
         img(24, 48, 192, 192, 'x_raised'),
         '<control type="image"><left>72</left><top>96</top><width>96</width><height>96</height><texture colordiffuse="ccffffff">common/aeon_mi_person.png</texture></control>',
         '<control type="image"><left>24</left><top>48</top><width>192</width><height>192</height><aspectratio>scale</aspectratio><texture background="true">$INFO[ListItem.Icon]</texture></control>',
         img(18, 42, 204, 204, 'aeon_white', 'common/aeon_outline_sq.png', '<visible>Control.HasFocus(52)</visible>').replace('<texture ', '<texture border="8" '),
         img(0, 256, 240, R, 'aeon_white', extra='<visible>Control.HasFocus(52)</visible>'),
         lab(8, 256, 224, R, '$INFO[ListItem.Label]', 'ui_24_semibold', 'aeon_onbar', 'center', '<visible>Control.HasFocus(52)</visible>'),
         lab(8, 256, 224, R, '$INFO[ListItem.Label]', 'ui_24_semibold', 'ffffffff', 'center', '<visible>!Control.HasFocus(52)</visible>'),
         '</focusedlayout></control>',
         # foot: last login + Power
         img(X0, foot_y, W, R, 'x_deep'),
         lab(X0 + 32, foot_y, W - 64 - 260, R, '$INFO[Container(52).ListItem.Label2,$LOCALIZE[31881]  ,]', 'ui_22', 'a0ffffff'),
         ('<control type="button" id="20"><description>Power menu</description><left>%d</left><top>%d</top><width>260</width><height>%d</height>'
          '<label>[UPPERCASE]$LOCALIZE[31022][/UPPERCASE]</label><font>cap_20</font><align>center</align><aligny>center</aligny>'
          '<textcolor>f0ffffff</textcolor><focusedcolor>aeon_onbar</focusedcolor><texturefocus colordiffuse="aeon_white">common/white.png</texturefocus>'
          '<texturenofocus colordiffuse="x_raised">common/white.png</texturenofocus><onclick>ActivateWindow(ShutdownMenu)</onclick>'
          '<onup>52</onup><ondown>noop</ondown><onleft>noop</onleft><onright>noop</onright></control>' % (X0 + W - 260, foot_y, R)),
         '\t</include>\n']
    return '\n'.join(o)


# Aeon's page (rebuilt on every run)
s = rd('Includes_Misc.xml')
start = '\t<!-- %s: Aeon\'s login page -->' % MARK
if start in s:
    a = s.index(start)
    b = s.index('\t</include>\n', a) + len('\t</include>\n')
    s = s[:a] + aeon_page() + s[b:]
else:
    e = s.rindex('</includes>')
    s = s[:e] + aeon_page() + s[e:]
wr('Includes_Misc.xml', s)

# the window picks it for Aeon
s = rd('LoginScreen.xml')
if 'Login_PageAeon' not in s:
    old = '<include condition="!$EXP[FGS]">Login_PageClassic</include>'
    assert s.count(old) == 1
    s = s.replace(old, '<include condition="!$EXP[FGS] + $EXP[Aeon_VGlass]">Login_PageClassic</include><!-- %s -->\n'
                       '\t\t<include condition="!$EXP[Aeon_VGlass]">Login_PageAeon</include>' % MARK)
    wr('LoginScreen.xml', s)

# Fused Glass: rounded tile and frame on the classic page
s = rd('Includes_FGSWin.xml')
a = s.index('<include name="Login_PageClassic">')
b = s.index('\n\t</include>', a)
blk = s[a:b]
if MARK not in blk:
    for old, new in (
            ('<control type="image"><left>35</left><top>60</top><width>200</width><height>200</height><texture colordiffuse="x_raised">common/white.png</texture></control>',
             '<control type="image"><left>35</left><top>60</top><width>200</width><height>200</height><texture border="20" colordiffuse="x_raised">$VAR[Login_TileTex]</texture></control>'),
            ('<control type="image"><left>5</left><top>30</top><width>260</width><height>260</height><texture colordiffuse="x_raised">common/white.png</texture></control>',
             '<control type="image"><left>5</left><top>30</top><width>260</width><height>260</height><texture border="20" colordiffuse="x_raised">$VAR[Login_TileTex]</texture></control>'),
            ('<texture border="8" colordiffuse="aeon_white">common/aeon_outline_sq.png</texture><visible>Control.HasFocus(52)</visible>',
             '<texture border="8" colordiffuse="aeon_white">common/aeon_outline_sq.png</texture><visible>Control.HasFocus(52) + !$EXP[Aeon_FGlass]</visible>')):
        assert blk.count(old) == 1, old
        blk = blk.replace(old, new)
    ring = ('<control type="image"><left>2</left><top>27</top><width>266</width><height>266</height><texture border="23" colordiffuse="ffffffff">fg/ring20.png</texture>'
            '<visible>Control.HasFocus(52) + $EXP[Aeon_FGlass]</visible></control><!-- %s -->' % MARK)
    k = blk.index('<control type="label"><left>-40</left><top>306</top>')
    blk = blk[:k] + ring + blk[k:]
    s = s[:a] + blk + s[b:]
    c = s.index('\t<include name="Login_PageClassic">') if '\t<include name="Login_PageClassic">' in s else s.index('<include name="Login_PageClassic">')
    s = s[:c] + '<variable name="Login_TileTex"><value condition="$EXP[Aeon_FGlass]">fg/r20.png</value><value>common/white.png</value></variable>\n\t' + s[c:]
    wr('Includes_FGSWin.xml', s)
print('ok')
