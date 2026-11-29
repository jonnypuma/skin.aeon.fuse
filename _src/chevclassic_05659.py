# -*- coding: utf-8 -*-
"""0.56.59 chevclassic: navigation chevrons on the classic information page (VidInfo_PageClassic: Aeon, Aeon Glass,
Fused Glass), like Fusion's (fgschev_05656 / fgschevup_05657). The user's canvas notes (board 9, film information
Down x1-x4, all three looks, 2026-11-29): "should have chevrons like Fusion has for navigation hints".
- Down: the name of the next section that has items (In this file, Cast, Recommended, Similar titles, Reviews) with
  a bobbing down chevron under it, bottom centre, on a fade (Aeon: the page ground; the glass looks: near black over the fanart) so it reads over the card that peeks.
- Up: while a section has focus, an up chevron at the top centre with the name of what Up leads to (the section
  above that has items, or the title), on the same fade from the top.
Bob 900 ms sine like Fusion, off with Reduce motion. Section names reuse existing strings. Repeatable."""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '1080i', 'Includes_VideoInfo.xml')
FADE = os.path.join(HERE, '..', 'media', 'common', 'aeon_fade_up.png')
MARK = '<!-- 0.56.59 chevclassic -->'

F = {k: 'Control.HasFocus(%s)' % k for k in ('9309', '50', '9301', '9302', '9303')}
SEC = '[%s]' % ' | '.join(F.values())
MEDIA = '$EXP[VidInfo_HasMedia]'
CAST = 'Integer.IsGreater(Container(50).NumItems,0)'
REC = 'Integer.IsGreater(Container(9301).NumItems,0)'
SIM = 'Integer.IsGreater(Container(9302).NumItems,0)'
REV = 'Integer.IsGreater(Container(9303).NumItems,0)'
L_MEDIA = '$ADDON[skin.aeon.fuse 32481]'

# what Down leads to: the first section below the focus that has items
NEXT = [
    ('!%s + %s' % (SEC, MEDIA), L_MEDIA),
    ('[!%s | %s] + %s' % (SEC, F['9309'], CAST), '$VAR[VidInfo_CastHeader]'),
    ('[!%s | %s | %s] + %s' % (SEC, F['9309'], F['50'], REC), '$LOCALIZE[31571]'),
    ('[!%s | %s | %s | %s] + %s' % (SEC, F['9309'], F['50'], F['9301'], SIM), '$LOCALIZE[31572]'),
    ('!%s + %s' % (F['9303'], REV), '$LOCALIZE[31886]'),
]
# what Up leads to, while a section has focus
PREV = [
    ('%s + %s' % (F['9303'], SIM), '$LOCALIZE[31572]'),
    ('[%s | %s] + %s' % (F['9303'], F['9302'], REC), '$LOCALIZE[31571]'),
    ('[%s | %s | %s] + %s' % (F['9303'], F['9302'], F['9301'], CAST), '$VAR[VidInfo_CastHeader]'),
    ('[%s | %s | %s | %s] + %s' % (F['9303'], F['9302'], F['9301'], F['50'], MEDIA), L_MEDIA),
]


def variables():
    nxt = '\t<variable name="VidInfo_C_Next">%s</variable>\n' % ''.join('<value condition="%s">%s</value>' % c for c in NEXT)
    prv = '\t<variable name="VidInfo_C_Prev">%s<value>$INFO[ListItem.Title]</value></variable>\n' % ''.join(
        '<value condition="%s">%s</value>' % c for c in PREV)
    fade = ('\t<variable name="VidInfo_C_Fade"><value condition="$EXP[Aeon_VGlass]">f50a0b0e</value>'
            '<value>$VAR[AG_Ground]</value></variable>\n')
    return nxt + prv + fade


BOB = ('<animation effect="slide" start="0,0" end="0,%d" time="900" tween="sine" easing="inout" loop="true" reversible="false" '
       'condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation>')


def block():
    down_vis = ' | '.join('[%s]' % c for c, _ in NEXT)
    return (MARK +
            # down
            '<control type="group"><visible>%s</visible><animation effect="fade" time="250">VisibleChange</animation>'
            '<control type="image"><left>0</left><top>900</top><width>1920</width><height>180</height>'
            '<texture colordiffuse="$VAR[VidInfo_C_Fade]">common/aeon_fade_up.png</texture></control>'
            '<control type="label"><left>0</left><top>984</top><width>1920</width><height>30</height><align>center</align><aligny>center</aligny>'
            '<font>st_cap_16</font><textcolor>bfffffff</textcolor><label>[UPPERCASE]$VAR[VidInfo_C_Next][/UPPERCASE]</label></control>'
            '<control type="image"><left>940</left><top>1016</top><width>40</width><height>40</height><aspectratio>keep</aspectratio>'
            '<texture colordiffuse="bfffffff">aeon/icons/chevron_down.png</texture>%s</control></control>'
            # up
            '<control type="group"><visible>%s</visible><animation effect="fade" time="250">VisibleChange</animation>'
            '<control type="image"><left>0</left><top>0</top><width>1920</width><height>200</height>'
            '<texture colordiffuse="$VAR[VidInfo_C_Fade]" flipy="true">common/aeon_fade_up.png</texture></control>'
            '<control type="image"><left>940</left><top>14</top><width>40</width><height>40</height><aspectratio>keep</aspectratio>'
            '<texture colordiffuse="bfffffff">aeon/icons/chevron_up.png</texture>%s</control>'
            '<control type="label"><left>0</left><top>58</top><width>1920</width><height>30</height><align>center</align><aligny>center</aligny>'
            '<font>st_cap_16</font><textcolor>bfffffff</textcolor><label>[UPPERCASE]$VAR[VidInfo_C_Prev][/UPPERCASE]</label></control>'
            '</control>' % (down_vis, BOB % 8, SEC, BOB % -8) + MARK + '\n\t\t')


def fade_png():
    from PIL import Image
    im = Image.new('RGBA', (4, 128), (255, 255, 255, 0))
    for y in range(128):
        a = int(255 * min(1.0, (y / 127.0) / 0.5) ** 1.4)      # solid for the half at the screen edge
        for x in range(4):
            im.putpixel((x, y), (255, 255, 255, a))
    im.save(FADE, optimize=True)


fade_png()
s = io.open(P, encoding='utf-8').read()
a = s.index('<include name="VidInfo_PageClassic">')
b = s.index('\n\t</include>', a)
t = s[a:b]
if MARK in t:
    i = t.index(MARK)
    j = t.index(MARK, i + 1) + len(MARK) + len('\n\t\t')
    t = t[:i] + t[j:]
k = t.index('<include>VidInfo_FullPlot</include>')
t = t[:k] + block() + t[k:]
s = s[:a] + t + s[b:]
v0 = '\t<variable name="VidInfo_C_Next">'
if v0 in s:
    i = s.index(v0)
    j = s.index('</variable>\n', s.index('\t<variable name="VidInfo_C_Prev">', i)) + len('</variable>\n')
    while s[j:].startswith('\t<variable name="VidInfo_C_Fade">'):
        j = s.index('</variable>\n', j) + len('</variable>\n')
    s = s[:i] + s[j:]
i = s.index('\t<variable name="VidInfo_CastHeader">')
s = s[:i] + variables() + s[i:]
io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('ok')
