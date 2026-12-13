# -*- coding: utf-8 -*-
"""0.58.8 Year and genre in the rotating Movies spotlight (9421), the same line as over the poster strip (9301): the
user, 2026-12-12: "why don't random movies on the movies home menu spotlight show year and genre like submenu item
spotlights? they should show the same info". The logo / title of a film goes 16 px up for it, as in the strip.
TV shows and Music keep their own chips. Repeatable; run from the skin folder."""
import io
import re

HOME, SUB = '1080i/Includes_Aeon_Home.xml', '1080i/Includes_Aeon_Sub.xml'


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wr(p, t):
    io.open(p, 'w', encoding='utf-8', newline='').write(t)


home, sub = rd(HOME), rd(SUB)
B0, B1 = '\t<!-- 0.58.8 year and genre of the Movies spotlight (_src/spotline_0588.py) -->\n', '\t<!-- /0.58.8 year and genre -->\n'
if B0 not in sub:
    li = 'Container(9421).ListItem'
    yg = '$INFO[%s.Year]$INFO[%s.Genre,  ·  ,]' % (li, li)
    var = (B0 + '\t<variable name="Aeon_SIDLabel9421">\n'
           '\t\t<value condition="String.IsEmpty(%s.Year) + $EXP[Aeon_FGlass]">$INFO[%s.Genre]</value>\n' % (li, li) +
           '\t\t<value condition="String.IsEmpty(%s.Year)">[UPPERCASE]$INFO[%s.Genre][/UPPERCASE]</value>\n' % (li, li) +
           '\t\t<value condition="$EXP[Aeon_FGlass]">%s</value>\n\t\t<value>[UPPERCASE]%s[/UPPERCASE]</value>\n\t</variable>\n' % (yg, yg) + B1)
    i = sub.index('\t<variable name="Aeon_SIDLabel9301">')
    wr(SUB, sub[:i] + var + sub[i:])
if '<!-- 0.58.8 spotline -->' not in home:
    # the line itself, as the strip's
    a = '\t\t\t\t<visible>$EXP[Aeon_SP2Show_movies]</visible>\n\t\t\t\t<control type="grouplist">\n'
    assert home.count(a) == 1
    line = re.search(r'\t*<control type="label">(?:(?!</control>).)*\$VAR\[Aeon_SIDLabel9301\]</label>(?:(?!</control>).)*</control>\n', home).group(0)
    line = line.replace('Aeon_SIDLabel9301', 'Aeon_SIDLabel9421')
    line = re.sub(r'<visible>.*?</visible>', '<visible>String.IsEqual(Container(9421).ListItem.DBType,movie)</visible>', line)
    home = home.replace(a, a.replace('\t\t\t\t<control type="grouplist">\n', '\t\t\t\t<!-- 0.58.8 spotline -->\n' + line + '\t\t\t\t<control type="grouplist">\n'))
    # logo and title 16 up, for films of list 9421 only
    m = re.search(r'\t<include name="Aeon_H_Spot2Item">\n(.*?)\n\t</include>\n', home, re.S)
    body = m.group(1)
    up = '\t\t\t<animation effect="slide" end="0,-16" time="0" condition="$PARAM[yearline] + String.IsEqual(ListItem.DBType,movie)">Conditional</animation>\n'
    for pos in ('<left>120</left><top>116</top><width>640</width><height>150</height>\n', '<left>120</left><top>186</top><width>1240</width><height>80</height>\n'):
        assert body.count(pos) == 1
        body = body.replace('\t\t\t' + pos, '\t\t\t' + pos + up)
    home = home.replace(m.group(0), '\t<include name="Aeon_H_Spot2Item">\n\t\t<param name="yearline">false</param>\n\t\t<definition>\n' + body + '\n\t\t</definition>\n\t</include>\n')
    i = home.index('id="9421"')
    j = home.index('</focusedlayout>', i)
    part = home[i:j]
    assert part.count('<include>Aeon_H_Spot2Item</include>') == 2
    home = home[:i] + part.replace('<include>Aeon_H_Spot2Item</include>', '<include content="Aeon_H_Spot2Item"><param name="yearline" value="true"/></include>') + home[j:]
    wr(HOME, home)
