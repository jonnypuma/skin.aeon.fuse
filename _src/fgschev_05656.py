# -*- coding: utf-8 -*-
"""0.56.56 Fusion video information (VidInfo_PageFGS; user's canvas notes on the film and the show page: "Should be a
chevron pointing downward with CAST label above it. Pressing down, slides CAST page up in an animation. Similarly, with
Recommended, Similar and Reviews"): the next section no longer peeks in at the foot of each screen; a centred label
with a down chevron under it names it (Cast on screen 1, then Recommended, Similar, Reviews - the next one that has
items). Down slides the page up as before (340 ms), and the section fades in as it arrives. The rows only fade (alpha),
they stay focusable, so the navigation is unchanged. Run after _src/fgsvideoinfo_05653.py. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_VideoInfo.xml')
A = '<!-- 0.56.53 fgs video info: begin -->'
B = '<!-- 0.56.53 fgs video info: end -->'
MARK = '<!-- 0.56.56 fgschev -->'
SCR = '[Control.HasFocus(50) | Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)]'
# when each section shows: the cast from screen 2 on, Recommended from its own screen, ...
SHOW = {
    '50': SCR,
    '9301': '[Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)]',
    '9302': '[Control.HasFocus(9302) | Control.HasFocus(9303)]',
    '9303': 'Control.HasFocus(9303)',
}
HEAD_TOP = {'50': 870, '9301': 1524, '9302': 2024, '9303': 2524}


def fade(cond):
    return ('<animation effect="fade" start="100" end="0" time="200" condition="!%s">Conditional</animation>' % cond)


VISIBLE = '[![Control.HasFocus(50) | Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)] + Integer.IsGreater(Container(50).NumItems,0)] | [[![Control.HasFocus(50) | Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)] | Control.HasFocus(50)] + Integer.IsGreater(Container(9301).NumItems,0)] | [[![Control.HasFocus(50) | Control.HasFocus(9301) | Control.HasFocus(9302) | Control.HasFocus(9303)] | Control.HasFocus(50) | Control.HasFocus(9301)] + Integer.IsGreater(Container(9302).NumItems,0)] | [!Control.HasFocus(9303) + Integer.IsGreater(Container(9303).NumItems,0)]'


def chevron():
    nxt = ('<variable name="VidInfo_NextSection">'
           '<value condition="!%s + Integer.IsGreater(Container(50).NumItems,0)">$VAR[VidInfo_CastHeader]</value>'
           '<value condition="[!%s | Control.HasFocus(50)] + Integer.IsGreater(Container(9301).NumItems,0)">$LOCALIZE[31571]</value>'
           '<value condition="[!%s | Control.HasFocus(50) | Control.HasFocus(9301)] + Integer.IsGreater(Container(9302).NumItems,0)">$LOCALIZE[31572]</value>'
           '<value condition="!Control.HasFocus(9303) + Integer.IsGreater(Container(9303).NumItems,0)">$LOCALIZE[31886]</value>'
           '</variable>' % (SCR, SCR, SCR))
    ctl = ('<control type="group">' + MARK +
           '<visible>%s</visible>' % VISIBLE + '<animation effect="fade" time="250">VisibleChange</animation>'
           '<control type="label"><left>0</left><top>936</top><width>1920</width><height>30</height><align>center</align><aligny>center</aligny>'
           '<font>st_cap_16</font><textcolor>bfffffff</textcolor><label>[UPPERCASE]$VAR[VidInfo_NextSection][/UPPERCASE]</label></control>'
           '<control type="image"><left>940</left><top>974</top><width>40</width><height>40</height><aspectratio>keep</aspectratio>'
           '<texture colordiffuse="bfffffff">aeon/icons/chevron_down.png</texture>'
           '<animation effect="slide" start="0,0" end="0,8" time="900" tween="sine" easing="inout" loop="true" reversible="false" condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation></control>'
           '</control>')
    return nxt, ctl


def page(b):
    if MARK in b:
        return b
    for lid, cond in SHOW.items():
        # the section's heading group
        top = HEAD_TOP[lid]
        k = b.find('<control type="label"><left>120</left><top>%d</top><width>1000</width>' % top)
        if k < 0:
            raise SystemExit('fgschev: heading %s' % lid)
        g = b.rfind('<control type="group"><visible>', 0, k)
        v = b.index('</visible>', g) + len('</visible>')
        b = b[:v] + fade(cond) + b[v:]
        # the list itself
        # (right after the list's own tag: a list without a <visible> of its own would take the first one inside a card)
        tag = '<control type="list" id="%s">' % lid
        i = b.index(tag) + len(tag)
        b = b[:i] + fade(cond) + b[i:]
    nxt, ctl = chevron()
    k = b.index('<include>VidInfo_FullPlot</include>')
    return b[:k] + ctl + b[k:], nxt


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index(A)
    j = s.index(B, i)
    seg, nxt = page(s[i:j])
    s = s[:i] + seg + s[j:]
    k = s.index(A)
    s = s[:k] + '\t' + nxt + '\n\t' + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgschev: Includes_VideoInfo.xml')


if __name__ == '__main__':
    main()
