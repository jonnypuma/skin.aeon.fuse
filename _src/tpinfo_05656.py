# -*- coding: utf-8 -*-
"""0.56.56 the trickplay preview (service.trickplay, DialogSeekBar groups 94100...) floated over the player information
page in every look (box shots of 2026-11-20/21: over the title in Aeon, over the text in Aeon Glass, over the cast in
Fused Glass / Fusion): it follows the seek bar of the OSD, which that page does not show. It now hides while the
information page (fullscreeninfo) is open. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'DialogSeekBar.xml')
ADD = ' + !Window.IsVisible(fullscreeninfo)'


def main():
    s = io.open(P, encoding='utf-8').read()
    t, n = re.subn(r'(<visible>String\.IsEqual\(Window\.Property\(Trickplay\.PreviewVisible\),true\)[^<]*?)(</visible>)',
                   lambda m: m.group(0) if ADD in m.group(1) else m.group(1) + ADD + m.group(2), s)
    if t != s:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
        print('tpinfo: DialogSeekBar.xml', n)


if __name__ == '__main__':
    main()
