# -*- coding: utf-8 -*-
"""0.56.59 volfg: Fused Glass uses Fusion's volume indicator (the vertical pill at the right edge) instead of the strip
at the top. The user's canvas note (board 12, Fused Glass, 2026-11-28): "should use the same volume indicator as
Fusion". Aeon / Aeon Glass keep theirs. Repeatable."""
import io
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'DialogVolumeBar.xml')
s = io.open(F, encoding='utf-8').read()
old = ('<include condition="!$EXP[FGS]">Vol_PageClassic</include>', '<include condition="$EXP[FGS]">Vol_PageFGS</include>')
if 'volfg' not in s:
    assert all(s.count(o) == 1 for o in old)
    s = s.replace(old[0], '<include condition="!$EXP[Aeon_FGlass]">Vol_PageClassic</include><!-- 0.56.59 volfg: both Fused Glass looks take the pill -->')
    s = s.replace(old[1], '<include condition="$EXP[Aeon_FGlass]">Vol_PageFGS</include>')
    io.open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok')
