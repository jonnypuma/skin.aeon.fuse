# -*- coding: utf-8 -*-
"""0.56.59 addonfan: add-on information draws the add-on's fanart faint (10 %) in every look, as Fusion has since
0.56.58 (fgsnum, fgsfan): a title-card fanart (the helper's "AEON FUSE / HELPER" and its big icon) no longer stands
behind the cards in Aeon, Aeon Glass and Fused Glass either. The user, 2026-11-28: "do these" (the known leftover).
The Fusion group loses its FGS condition; the backdrop-strength include goes. Add-on browser / settings keep theirs.
Repeatable."""
import io
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'DialogAddonInfo.xml')
s = io.open(F, encoding='utf-8').read()
if 'addonfan' not in s:
    old = ('<include content="Aeon_AddonFanart" condition="!$EXP[FGS]"><param name="art" value="$INFO[ListItem.Art(fanart)]"/>'
           '<param name="cond" value="!String.IsEmpty(ListItem.Art(fanart))"/></include>')
    assert s.count(old) == 1
    s = s.replace(old, '<!-- 0.56.59 addonfan: every look draws the fanart faint (the group below) -->')
    v = '<visible>$EXP[FGS] + !String.IsEmpty(ListItem.Art(fanart)) + !Skin.HasSetting(aeon.nobackdrop)</visible>'
    assert s.count(v) == 1
    s = s.replace(v, '<visible>!String.IsEmpty(ListItem.Art(fanart)) + !Skin.HasSetting(aeon.nobackdrop)</visible>')
    io.open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok')
