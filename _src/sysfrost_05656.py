# -*- coding: utf-8 -*-
"""0.56.56 Aeon Glass System screen (Aeon_MenuRow, Settings.xml's Glass look; user's canvas note: "frosted glass
highlight bar"): the focused entry was marked by two thin rules and a 5 px white bar on the divider. It is the Aeon Glass
focus now: one frosted rectangle (common/aeon_row_glass.png) across the row, square. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Aeon_Menu.xml')
NEW = ('<control type="image"><!-- 0.56.56 sysfrost: the Aeon Glass frosted focus -->'
       '<left>360</left><top>0</top><width>1200</width><height>100</height>'
       '<texture colordiffuse="ffffffff">common/aeon_row_glass.png</texture></control>')


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'sysfrost' in s:
        return
    i = s.index('<include name="Aeon_MenuRow">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    k = b.index('<include>Aeon_LandFocusAll</include><!-- 0.56.20 system_screen -->')
    e = b.index('\n\t\t\t</control>\n\t\t\t<!-- icon', k) + 1   # the focused group's own end (not a nested image's)
    b = b[:k] + '<include>Aeon_LandFocusAll</include><!-- 0.56.20 system_screen -->\n\t\t\t\t' + NEW + '\n' + b[e:]
    s = s[:i] + b + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('sysfrost: Includes_Aeon_Menu.xml')


if __name__ == '__main__':
    main()
