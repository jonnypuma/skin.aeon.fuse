# -*- coding: utf-8 -*-
"""0.56.59 seekthumb: seeking without the OSD in Aeon Glass / Fused Glass / Fusion (DialogSeekBar group 94101), the
trickplay thumbnail did not sit over the playhead, so the time bubble under it was off-centre. The user's canvas notes
(board 14, 2026-11-28): "why is the time pill not centered under the trickplay thumb?". The bubble (AGOSD_Bubble) is
centred on the playhead: 292 + 13.3 px per percent. The thumbnail (296 wide) now uses the same line: left = 144 + 13.3
per preview slot (0-100), so its middle is over the playhead and over the bubble. Repeatable."""
import io
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'DialogSeekBar.xml')
s = io.open(F, encoding='utf-8').read()
a = s.index('<control type="group" id="94101">')
b = s.index('<control type="image">', a)
head = s[a:b]


def new(m):
    slot = int(m.group(2))
    return '%s%g,0%s' % (m.group(1), round(144 + 13.3 * slot, 1), m.group(3))


pat = re.compile(r'(<animation effect="slide" end=")[\d.]+,0(" time="0" condition="String\.IsEqual\(Window\.Property\(Trickplay\.PreviewSlot\),(\d+)\)">)')
head2, n = pat.subn(lambda m: '%s%g,0%s' % (m.group(1), round(144 + 13.3 * int(m.group(3)), 1), m.group(2)), head)
if 'seekthumb' not in head2:
    head2 = head2.replace('<control type="group" id="94101">', '<control type="group" id="94101"><!-- 0.56.59 seekthumb: centred on the playhead -->', 1)
s = s[:a] + head2 + s[b:]
io.open(F, 'w', encoding='utf-8', newline='').write(s)
print('slots', n)
