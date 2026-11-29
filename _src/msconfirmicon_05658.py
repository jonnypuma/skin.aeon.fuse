"""0.56.58 msconfirmicon: CoreELEC's own icon in the Aeon menu styles' yes / no dialog (as in the classic and Fusion
dialogs since 0.56.43): it takes the place of the info icon in the style's poster box when the heading names CoreELEC
(its update question at start-up). Run after _src/ms_menus.py. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_MenuStyles.xml')
CE = 'String.Contains(Control.GetLabel(1),CoreELEC)'
# style: (left, top, size) of the icon, centred in the box the info icon sits in
POS = {'bridge': (36, 228, 120), 'mosaic': (796, 228, 120), 'ledger': (8, 32, 80), 'tabslab': (1100, 276, 96)}

s = open(F, encoding='utf-8').read()
for st, (l, t, z) in POS.items():
    a = s.index('<include name="MS_Confirm_%s">' % st)
    b = s.index('\n\t</include>', a)
    c = s[a:b]
    if 'msconfirmicon' in c:
        continue
    m = re.search(r'(<control type="image"><left>\d+</left><top>\d+</top><width>56</width><height>56</height><aspectratio>keep</aspectratio>'
                  r'<texture colordiffuse="ccffffff">aeon/icons/info.png</texture><visible>)(!\[\$EXP\[MS_DlgHasPoster\]\])(</visible></control>)', c)
    assert m, st
    icon = ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><aspectratio>keep</aspectratio>'
            '<texture background="true">$INFO[System.AddonIcon(service.coreelec.settings)]</texture><visible>%s</visible></control>'
            '<!-- 0.56.58 msconfirmicon: CoreELEC asks -->' % (l, t, z, z, CE))
    new = m.group(1) + m.group(2) + ' + !' + CE + m.group(3) + icon
    # the CoreELEC icon goes in the poster box: the poster itself stays off for CoreELEC (no list item behind it)
    c = c[:m.start()] + new + c[m.end():]
    s = s[:a] + c + s[b:]
open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok')
