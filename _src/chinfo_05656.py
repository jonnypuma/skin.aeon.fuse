# -*- coding: utf-8 -*-
"""0.56.56 Live TV channels, the panel beside the list (FG_PVRChannels: Fused Glass and Fusion; user's canvas note on
Fusion: "Make channel logo and channel name label smaller size, and move channel name up next to the channel logo"):
the logo 260 x 150 -> 150 x 84 with the channel name beside it (28 px bold), the Now line and the programme title
(52 -> 36 px) move up under them. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
s = io.open(P, encoding='utf-8').read()
i = s.index('<include name="FG_PVRChannels">')
j = s.index('\n\t</include>', i)
b = s[i:j]
o = b
logo_old = ('<control type="image"><left>1164</left><top>170</top><width>260</width><height>150</height><aspectratio align="left">keep</aspectratio>'
            '<fadetime>200</fadetime><texture background="true">$INFO[Container(50).ListItem.Icon]</texture></control>')
logo_new = ('<control type="image"><left>1164</left><top>170</top><width>150</width><height>84</height><aspectratio align="left">keep</aspectratio>'
            '<fadetime>200</fadetime><texture background="true">$INFO[Container(50).ListItem.Icon]</texture></control>'
            '<control type="label"><left>1330</left><top>170</top><width>454</width><height>84</height><aligny>center</aligny>'
            '<font>un_lb_ui_28_bold</font><textcolor>ffffffff</textcolor><scroll>true</scroll>'
            '<label>$INFO[Container(50).ListItem.ChannelName]</label></control><!-- 0.56.56 chinfo -->')
b = b.replace(logo_old, logo_new, 1)
b = b.replace('<control type="label"><left>1164</left><top>336</top><width>620</width><height>28</height><aligny>center</aligny><font>hm_cap_16</font>',
              '<control type="label"><left>1164</left><top>278</top><width>620</width><height>28</height><aligny>center</aligny><font>hm_cap_16</font>', 1)
b = b.replace('<control type="label"><left>1164</left><top>364</top><width>620</width><height>76</height><aligny>center</aligny><font>un_pl_display_52</font>',
              '<control type="label"><left>1164</left><top>312</top><width>620</width><height>60</height><aligny>center</aligny><font>un_lb_font36_title</font>', 1)
if b != o:
    s = s[:i] + b + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('chinfo: Includes_Fused.xml')
