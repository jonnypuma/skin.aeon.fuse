"""0.56.58 mskbsearch: Aeon (Bridge menu style) keyboard opened over the Search page (1150) sits two rows lower, under
the search field and its hint lines (its header covered the field). Run after ms_menus.py / make_keyboard.py. Repeatable."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_MenuStyles.xml')
s = open(F, encoding='utf-8').read()
a = s.index('<include name="MS_Kb_bridge">'); b = s.index('\n\t</include>', a); t = s[a:b]
o = '<control type="group"><left>160</left><top>252</top>'
w = o + '<animation effect="slide" start="0,0" end="0,144" time="0" condition="Window.IsVisible(1150)">Conditional</animation><!-- mskbsearch -->'
if 'mskbsearch' not in t:
    assert t.count(o) == 1
    t = t.replace(o, w)
s = s[:a] + t + s[b:]
open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok')
