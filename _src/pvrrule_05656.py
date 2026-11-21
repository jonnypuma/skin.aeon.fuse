# -*- coding: utf-8 -*-
"""0.56.56 Live TV (Aeon / Aeon Glass): the page header's rule (AG_TopBar, y 168) ran through the area tabs (y 136-180):
Fuse used to hide it, so removing Fuse showed it (user: "many top menu live tv buttons overlap the horizontal line
underneath them"). Misc_PVRFrame passes rule=false to AG_TopBar and draws its own rule under the tabs (y 183). Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')
s = io.open(P, encoding='utf-8').read()
o = s
i = s.index('<include name="Misc_PVRFrame">')
j = s.index('\n\t</include>', i)
b = s[i:j]
old = ('\t\t\t<include content="AG_TopBar" condition="!Skin.HasSetting(aeon.fglass)">\n\t\t\t\t<param name="index" value="10"/>\n')
if old in b and 'pvrrule' not in b:
    b = b.replace(old, '\t\t\t<!-- 0.56.56 pvrrule: the header rule under the tabs, not through them -->\n'
                       '\t\t\t<control type="image"><left>120</left><top>183</top><width>1680</width><height>1</height>'
                       '<texture colordiffuse="30ffffff">common/white.png</texture><visible>!Skin.HasSetting(aeon.fglass)</visible></control>\n'
                  + old + '\t\t\t\t<param name="rule" value="false"/>\n', 1)
    s = s[:i] + b + s[j:]
if s != o:
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('pvrrule: Includes_Misc.xml')
