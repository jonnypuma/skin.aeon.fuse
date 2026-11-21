# -*- coding: utf-8 -*-
"""0.56.56 Live TV tab row (Misc_PVRSubNav): the open tab's light pill (Misc_PVRTabSel, the six r22 images) drew round in
every look; Aeon and Aeon Glass are hard-edged (design language 2026-11-20): Misc_PVRTabTex = fg/r22.png in Fused Glass,
a square fill otherwise. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')
VAR = ('\t<!-- 0.56.56 pvrtabs -->\n\t<variable name="Misc_PVRTabTex">\n\t\t<value condition="Skin.HasSetting(aeon.fglass)">fg/r22.png</value>\n'
       '\t\t<value>common/aeon_row_flat64.png</value>\n\t</variable>\n')
s = io.open(P, encoding='utf-8').read()
o = s
s = re.sub(r'(<texture border="22" colordiffuse="\$VAR\[Misc_PVRTabSel\]">)fg/r22\.png(</texture>)', r'\1$VAR[Misc_PVRTabTex]\2', s)
if 'name="Misc_PVRTabTex"' not in s:
    k = s.index('\t<variable name="Misc_PVRTabSel">') if '<variable name="Misc_PVRTabSel">' in s else s.index('\t<include name="Misc_PVRList">')
    s = s[:k] + VAR + s[k:]
if s != o:
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('pvrtabs: Includes_Misc.xml')
