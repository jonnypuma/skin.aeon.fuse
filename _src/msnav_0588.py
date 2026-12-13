# -*- coding: utf-8 -*-
"""0.58.8 media source dialog, Fused Glass style: Left from Browse / Add / Remove (grouplist 9000) went to the path list's
scroll bar (60), which is hidden while the paths fit, so the focus stayed (box walk 2026-12-13). Left now goes to the
scroll bar when it shows, else to the paths, else (no paths yet) to the name. Re-run after the generator of
FGS_MediaSource3. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
NEW = ('<onleft condition="Control.IsVisible(60)">60</onleft>'
       '<onleft condition="!Control.IsVisible(60) + Integer.IsGreater(Container(10).NumItems,0)">10</onleft>'
       '<onleft condition="!Control.IsVisible(60) + !Integer.IsGreater(Container(10).NumItems,0)">12</onleft>')


def main():
    s = io.open(P, encoding='utf-8', newline='').read()
    i = s.index('<include name="FGS_MediaSource3"')
    j = s.index('<control type="grouplist" id="9000">', i)
    k = s.index('<control ', j + 10)
    head = s[j:k]
    new = re.sub(r'(?:<onleft(?: condition="[^"]*")?>[^<]*</onleft>)+', NEW, head, count=1)
    assert new.count('<onleft') == 3, head
    s = s[:j] + new + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='').write(s)
    print('9000 onleft fixed')


if __name__ == '__main__':
    main()
