# -*- coding: utf-8 -*-
"""0.56.56 Aeon Glass: the media chips (FG_ChipTex_old: info page, library bars) were rounded (fg/r8.png, 0.56.20
fuse_survey); Aeon Glass is hard-edged like Aeon, so the chip fill is square. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
OLD = ('<include name="FG_ChipTex_old"><texturenofocus border="8" colordiffuse="44ffffff">fg/r8.png</texturenofocus></include>'
       '<!-- 0.56.20 fuse_survey: rounded in Aeon Glass -->')
NEW = ('<include name="FG_ChipTex_old"><texturenofocus colordiffuse="44ffffff">common/white.png</texturenofocus></include>'
       '<!-- 0.56.56 agchips: square in Aeon Glass (hard edges) -->')


def main():
    s = io.open(P, encoding='utf-8').read()
    if NEW in s:
        return
    if OLD not in s:
        raise SystemExit('agchips: anchor not found')
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s.replace(OLD, NEW, 1))
    print('agchips: Includes_Fused.xml')


if __name__ == '__main__':
    main()
