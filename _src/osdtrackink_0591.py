# -*- coding: utf-8 -*-
"""0.59.1 music controls, the album's songs beside the cover (list 701): the row the list stands on keeps the colours of
a normal row while the list has no focus. The bar only shows with focus, but the row's text was always the bar's ink:
in Aeon and Fused Glass the song playing was dark on dark until you moved into the list. Fits osdtracks_05645.py's page as
later scripts left it. Repeatable."""
import io
import os
import re
import xml.etree.ElementTree as E

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'MusicOSD.xml')
t = io.open(P, encoding='utf-8').read()
a = t.index('<control type="list" id="701">')
b = t.index('</control>\n\t\t</control>', t.index('<onclick>RunScript(script.aeon.helper,osdplay', a))
seg = t[a:b]
if '<!--ink-->' in seg:
    print('song list: already done')
else:
    item = re.search(r'<itemlayout[^>]*>(.*?)</itemlayout>', seg, re.S).group(1)
    f = re.search(r'(<focusedlayout[^>]*><control type="image">.*?</control>)(.*?)(\t*</focusedlayout>)', seg, re.S)
    assert 'Aeon_MenuFocusTex' in f.group(1) and f.group(2).count('OnBarInk') >= 3 and 'OnBarInk' not in item
    new = (f.group(1) + '<!--ink-->\n\t\t\t\t\t<control type="group"><visible>Control.HasFocus(701)</visible>' + f.group(2).rstrip('\t')
           + '\t\t\t\t\t</control>\n\t\t\t\t\t<control type="group"><visible>!Control.HasFocus(701)</visible>' + item.rstrip('\t') + '\t\t\t\t\t</control>\n' + f.group(3))
    seg = seg.replace(f.group(0), new)
    t = t[:a] + seg + t[b:]
    E.fromstring(t.encode('utf-8'))
    io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
    print('song list: done')
