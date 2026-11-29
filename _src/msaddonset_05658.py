"""0.56.58 msaddonset: Aeon (Bridge menu style) add-on settings - the accent box over the categories says Categories
(31847, as the Fusion style) instead of the add-on's heading cut short, and the box over the settings carries the heading
once, whole (it was the kicker there too, under a stale category name). The position stub shows only while the
categories have focus (it was an empty grey block). Run after ms_menus.py. Repeatable."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_MenuStyles.xml')
s = open(F, encoding='utf-8').read()
a = s.index('<include name="MS_AddonSet_bridge">'); b = s.index('\n\t</include>', a); t = s[a:b]
R = [
    ('<left>302</left><top>164</top><width>356</width><height>64</height><align>left</align><aligny>center</aligny><font>font37</font><textcolor>ffffffff</textcolor><selectedcolor>ffffffff</selectedcolor><label>$INFO[Control.GetLabel(2)]</label>',
     '<left>302</left><top>164</top><width>356</width><height>64</height><align>left</align><aligny>center</aligny><font>font37</font><textcolor>ffffffff</textcolor><selectedcolor>ffffffff</selectedcolor><label>$LOCALIZE[31847]</label>'),
    ('<control type="label"><left>722</left><top>206</top><width>752</width><height>30</height><align>left</align><aligny>center</aligny><font>cap_20</font><textcolor>6cffffff</textcolor><selectedcolor>6cffffff</selectedcolor><label>$INFO[Control.GetLabel(2)]</label></control>',
     ''),
    ('<left>722</left><top>236</top><width>752</width><height>64</height><align>left</align><aligny>center</aligny><font>font37</font><textcolor>ffffffff</textcolor><selectedcolor>ffffffff</selectedcolor><label>$VAR[MS_OpenCat]</label>',
     '<left>722</left><top>184</top><width>752</width><height>144</height><align>left</align><aligny>center</aligny><font>font37</font><textcolor>ffffffff</textcolor><selectedcolor>ffffffff</selectedcolor><label>$INFO[Control.GetLabel(2)]</label>'),
    ('<control type="image"><left>690</left><top>112</top><width>240</width><height>72</height><texture colordiffuse="x_raised">common/white.png</texture></control>',
     '<control type="image"><left>690</left><top>112</top><width>240</width><height>72</height><texture colordiffuse="x_raised">common/white.png</texture><visible>CATFOCUS</visible></control>'),
]
CAT = ' | '.join('Control.HasFocus(%d)' % i for i in range(-200, -188))  # Kodi's category clones (MS_CatPos)
t = t.replace('<visible>ControlGroup(3).HasFocus()</visible>', '<visible>' + CAT + '</visible>')
R = [(o, w.replace('CATFOCUS', CAT)) for o, w in R]
n = 0
for o, w in R:
    if o in t:
        t = t.replace(o, w, 1); n += 1
    else:
        assert (w and w in t) or not w, o[:80]
s = s[:a] + t + s[b:]
open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok', n)
