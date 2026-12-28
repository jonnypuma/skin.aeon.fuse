"""0.59.1: the TV guide's header (Fused Glass, Fusion) describes the programme in focus.
In the guide grid Container(50).ListItem is the CHANNEL, whose title, times, progress and plot are those of the programme
on now; ListItem without a container is the programme in focus (seen on the box, 2026-12-27; Estuary reads it that way too).
Channel name, number and logo keep reading the channel. Run after any generator that writes FG_PVRGuideBack. Repeatable."""
import io
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HERE, '1080i', 'Includes_Fused.xml')
EVENT = r'(EpgEventTitle|Title|Label|Progress|StartDate|StartTime|EndTime|Duration|Plot)\b'
t = io.open(P, encoding='utf-8', newline='').read()
n = 0
for a, b in (('<variable name="FG_EpgHeadTitle">', '</variable>'), ('<include name="FG_PVRGuideBack">', '\n\t</include>')):
    i = t.index(a)
    j = t.index(b, i)
    part, k = re.subn(r'Container\(50\)\.ListItem\.' + EVENT, r'ListItem.\1', t[i:j])
    t, n = t[:i] + part + t[j:], n + k
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('guide header: %d reads changed to the programme in focus' % n)
