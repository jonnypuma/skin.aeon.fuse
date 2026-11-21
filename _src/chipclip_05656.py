# -*- coding: utf-8 -*-
"""0.56.56 information page (Aeon / Aeon Glass): the media chips lost their bottom edge under a two-line title. The text
column's list (300 high) clipped the chip row at y 504, the chips end at 512; 310 keeps them whole and still leaves
14 px above the Resume buttons (y 528). Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_VideoInfo.xml')
OLD = ('<width>1290</width><!-- 0.56.20 / 0.56.26: the chip row inside (1290 wide) is clipped to this list -->\n'
       '\t\t\t\t\t<height>300</height>')
NEW = ('<width>1290</width><!-- 0.56.20 / 0.56.26: the chip row inside (1290 wide) is clipped to this list -->\n'
       '\t\t\t\t\t<height>310</height><!-- 0.56.56 chipclip: whole chips under a two-line title -->')


def main():
    s = io.open(P, encoding='utf-8').read()
    if NEW in s:
        return
    if OLD not in s:
        raise SystemExit('chipclip: anchor not found')
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s.replace(OLD, NEW, 1))
    print('chipclip: Includes_VideoInfo.xml')


if __name__ == '__main__':
    main()
