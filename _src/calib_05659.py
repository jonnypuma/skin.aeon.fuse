# -*- coding: utf-8 -*-
"""0.56.59 calib: Video calibration - the help (two lines from Kodi) and the value ran into the pixel-ratio circle
(Kodi draws it centred, top at y 285) in every look (box shots 2026-11-29). Title / resolution / help / value move up
and the help label gets room for its two lines: the block ends at y 266. Repeatable."""
import io
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'SettingsScreenCalibration.xml')
s = io.open(F, encoding='utf-8').read()
for old, new in (('<description>window title</description>\n\t\t\t<left>0</left>\n\t\t\t<top>150</top>',
                  '<description>window title</description>\n\t\t\t<left>0</left>\n\t\t\t<top>40</top>'),
                 ('<description>resolution info</description>\n\t\t\t<left>0</left>\n\t\t\t<top>210</top>',
                  '<description>resolution info</description>\n\t\t\t<left>0</left>\n\t\t\t<top>96</top>'),
                 ('<description>control description and help</description>\n\t\t\t<left>200</left>\n\t\t\t<top>260</top>\n\t\t\t<width>1520</width>\n\t\t\t<height>50</height>',
                  '<description>control description and help</description>\n\t\t\t<left>200</left>\n\t\t\t<top>136</top>\n\t\t\t<width>1520</width>\n\t\t\t<height>80</height>\n\t\t\t<wrapmultiline>true</wrapmultiline>'),
                 ('<description>calibration value</description>\n\t\t\t<left>0</left>\n\t\t\t<top>320</top>',
                  '<description>calibration value</description>\n\t\t\t<left>0</left>\n\t\t\t<top>222</top>')):
    if new not in s:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
io.open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok')
