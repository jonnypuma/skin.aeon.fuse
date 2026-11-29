"""0.56.58 msselect: Aeon (Bridge menu style) select dialog - the accent header runs over the art and the list and ends
where the right column starts (it ended mid-list), and the position box is as wide as the column under it (240 of 460
left a hole). Run after ms_menus.py. Repeatable."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_MenuStyles.xml')
s = open(F, encoding='utf-8').read()
a = s.index('<include name="MS_Select_bridge">'); b = s.index('\n\t</include>', a); t = s[a:b]
R = [('<control type="image"><left>0</left><top>0</top><width>640</width><height>144</height><texture colordiffuse="$VAR[Aeon_BoxAccent]">',
      '<control type="image"><left>0</left><top>0</top><width>912</width><height>144</height><texture colordiffuse="$VAR[Aeon_BoxAccent]">'),
     ('<left>32</left><top>22</top><width>576</width><height>30</height>', '<left>32</left><top>22</top><width>848</width><height>30</height>'),
     ('<control type="label" id="1"><left>32</left><top>52</top><width>576</width>', '<control type="label" id="1"><left>32</left><top>52</top><width>848</width>'),
     ('<control type="image"><left>912</left><top>144</top><width>240</width><height>72</height><texture colordiffuse="x_deep">',
      '<control type="image"><left>912</left><top>144</top><width>460</width><height>72</height><texture colordiffuse="x_deep">')]
n = 0
for o, w in R:
    if o in t:
        t = t.replace(o, w); n += 1
    else:
        assert w in t, o
s = s[:a] + t + s[b:]
open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok', n)
