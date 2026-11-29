# -*- coding: utf-8 -*-
"""0.56.59 chguide: the channel's programmes over live TV (DialogPVRChannelGuide). The user's canvas notes (board 14,
all four looks, 2026-11-28): "channel logo is too big, put to the left of the channel name". The logo was a 560 x 300
box over the panel; now a 72 px logo left of the programme's name and time, the plot right under them. Repeatable."""
import io
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'DialogPVRChannelGuide.xml')
s = io.open(F, encoding='utf-8').read()
if 'chguide' not in s:
    old_logo = ('<left>0</left>\n\t\t\t\t<top>0</top>\n\t\t\t\t<width>list_panel_w</width>\n\t\t\t\t<height>300</height>\n'
                '\t\t\t\t<aspectratio align="left" aligny="top">keep</aspectratio>')
    assert s.count(old_logo) == 1
    s = s.replace(old_logo, '<!-- 0.56.59 chguide: a small logo left of the name -->\n\t\t\t\t<left>0</left>\n\t\t\t\t<top>0</top>\n'
                            '\t\t\t\t<width>72</width>\n\t\t\t\t<height>72</height>\n\t\t\t\t<aspectratio align="center" aligny="center">keep</aspectratio>')
    for old, new in (('<left>0</left>\n\t\t\t\t<top>320</top>\n\t\t\t\t<width>list_panel_w</width>',
                      '<left>92</left>\n\t\t\t\t<top>0</top>\n\t\t\t\t<width>468</width>'),
                     ('<left>0</left>\n\t\t\t\t<top>364</top>\n\t\t\t\t<width>list_panel_w</width>',
                      '<left>92</left>\n\t\t\t\t<top>42</top>\n\t\t\t\t<width>468</width>'),
                     ('<left>0</left>\n\t\t\t\t<top>408</top>', '<left>0</left>\n\t\t\t\t<top>100</top>')):
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    io.open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok')
