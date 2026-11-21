# -*- coding: utf-8 -*-
"""0.56.56 the Live TV channel list's focus bar (FG_PVRChannels; also the player's channel list FG_ChOSD) had 32 px
corners on a 68 px row: half-circle ends (user's canvas notes, Fused Glass and Fusion: "highlight focus bar is not same
pill shape as used elsewhere, this one is a semi-circle instead of rounded corners", "Use same rounded edge highlight bar
as elsewhere"). Now 16 px corners, as the other Fused Glass list highlights (r28 card, r16 highlight). Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
s = io.open(P, encoding='utf-8').read()
o = s
for name in ('FG_PVRChannels', 'FG_ChOSD'):
    i = s.index('<include name="%s">' % name)
    j = s.index('\n\t</include>', i)
    body = re.sub(r'(<height>68</height><texture )border="32"( colordiffuse="[^"]*">)fg/r32\.png', r'\1border="16"\2fg/r16.png', s[i:j])
    s = s[:i] + body + s[j:]
if s != o:
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('chbar: Includes_Fused.xml')
