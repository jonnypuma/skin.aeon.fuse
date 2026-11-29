# -*- coding: utf-8 -*-
"""0.56.57 Fusion information page (VidInfo_PageFGS), the way back up (user: "When on a tv show information page and
going down to CAST, there is no animated chevron to go back up, same for recommended, similar and reviews too").
While a section has focus (Cast 50, Recommended 9301, Similar 9302, Reviews 9303) an up chevron sits at the top centre,
bobbing like the down chevron (900 ms sine, off with Reduce motion), with the name of what Up leads to under it: the
section above that has items, or the title for Cast. Names come from the existing strings / VidInfo_CastHeader.
Run after _src/fgschev_05656.py. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_VideoInfo.xml')
A = '<!-- 0.56.53 fgs video info: begin -->'
B = '<!-- 0.56.53 fgs video info: end -->'
MARK = '<!-- 0.56.57 fgschevup -->'
ANCHOR = '<!-- 0.56.56 fgschev -->'

CAST = 'Integer.IsGreater(Container(50).NumItems,0)'
REC = 'Integer.IsGreater(Container(9301).NumItems,0)'
SIM = 'Integer.IsGreater(Container(9302).NumItems,0)'
VAR = ('<variable name="VidInfo_PrevSection">'
       '<value condition="Control.HasFocus(9303) + %s">$LOCALIZE[31572]</value>'
       '<value condition="[Control.HasFocus(9303) | Control.HasFocus(9302)] + %s">$LOCALIZE[31571]</value>'
       '<value condition="[Control.HasFocus(9303) | Control.HasFocus(9302) | Control.HasFocus(9301)] + %s">$VAR[VidInfo_CastHeader]</value>'
       '<value>$INFO[ListItem.Title]</value>'
       '</variable>' % (SIM, REC, CAST))
CTL = ('<control type="group">' + MARK +
       '<visible>Control.HasFocus(50) | Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)</visible>'
       '<animation effect="fade" time="250">VisibleChange</animation>'
       '<control type="image"><left>940</left><top>22</top><width>40</width><height>40</height><aspectratio>keep</aspectratio>'
       '<texture colordiffuse="bfffffff" flipy="true">aeon/icons/chevron_down.png</texture>'
       '<animation effect="slide" start="0,0" end="0,-8" time="900" tween="sine" easing="inout" loop="true" reversible="false" '
       'condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation></control>'
       '<control type="label"><left>0</left><top>66</top><width>1920</width><height>30</height><align>center</align><aligny>center</aligny>'
       '<font>st_cap_16</font><textcolor>bfffffff</textcolor><label>[UPPERCASE]$VAR[VidInfo_PrevSection][/UPPERCASE]</label></control>'
       '</control>')


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index(A)
    j = s.index(B, i)
    b = s[i:j]
    k = b.index(ANCHOR)
    g = b.rfind('<control type="group">', 0, k)      # the down chevron's own group: the new one goes in before it
    b = b[:g] + CTL + b[g:]
    s = s[:i] + b + s[j:]
    k = s.index(A)
    s = s[:k] + VAR + '\n\t' + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgschevup: Includes_VideoInfo.xml')


if __name__ == '__main__':
    main()
