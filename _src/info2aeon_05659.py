# -*- coding: utf-8 -*-
"""0.56.59 info2aeon: the player information's second page (file and season: Video / Audio / Subtitles, the file,
playing on) in Aeon and Aeon Glass; it was Fused Glass only. The user's canvas notes (board 15, Player information
page 2, 2026-11-29): Aeon "make on in Aeon styles", Aeon Glass "Make one in Aeon Glass style".
- FullInfo_Classic (DialogFullScreenInfo in Aeon / Aeon Glass): Down on page 1 opens page 2 and Up goes back, as in
  Fused Glass (Window(fullscreeninfo).Property(fgpage)); Left / Right still step, OK opens the OSD. Page 1's lower
  part hides while page 2 is up; the top bar stays.
- FullInfo_Page2Aeon: Fused Glass's page 2 content (FG_FullInfoPage2_Classic, so both stay the same lists) in a
  square card: AG_CardDense (Aeon: palette panel with its hairline frame; Aeon Glass: frosted with the dark layer
  over video), a head band behind the kick and title, the Overview / File and season tabs and the key hints square.
- The dialog's onloads (page 1 first, the helper's player facts) run in every look.
Run after mediasec_05659.py (it writes the Fused Glass page 2). Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
P = os.path.join(D, 'Includes_FusedPlayer.xml')
W = os.path.join(D, 'DialogFullScreenInfo.xml')
MARK = '0.56.59 info2aeon'
PAGE = 'Window(fullscreeninfo).Property(fgpage)'


def page2(fg):
    t = fg.replace('<include name="FG_FullInfoPage2_Classic">', '<include name="FullInfo_Page2Aeon">', 1)
    frame = re.search(r'<control type="image"><left>56</left><top>100</top>.*?fg/e32\.png</texture></control>', t, re.S)
    assert frame, 'frame'
    card = ('<control type="group"><left>96</left><top>140</top><width>1728</width><height>902</height><include>AG_CardDense</include></control>'
            '<control type="image"><left>96</left><top>140</top><width>1728</width><height>128</height>'
            '<texture colordiffuse="$VAR[Info2A_Band]">common/white.png</texture></control><!-- %s -->' % MARK)
    t = t[:frame.start()] + card + t[frame.end():]
    t = t.replace('<texturenofocus border="22" colordiffuse="29ffffff">fg/r22.png</texturenofocus><texturefocus border="22" colordiffuse="29ffffff">fg/r22.png</texturefocus>',
                  '<texturenofocus colordiffuse="29ffffff">common/white.png</texturenofocus><texturefocus colordiffuse="29ffffff">common/white.png</texturefocus>')
    t = t.replace('border="8" colordiffuse="59ffffff">fg/e8.png', 'border="8" colordiffuse="59ffffff">common/aeon_outline_sq.png')
    assert 'fg/' not in t, re.findall(r'fg/[a-z0-9_]+\.png', t)
    return t


s = io.open(P, encoding='utf-8').read()
a = s.index('<include name="FG_FullInfoPage2_Classic">')
b = s.index('\n\t</include>', a) + len('\n\t</include>')
new = '\t<!-- %s: Aeon / Aeon Glass player information page 2 -->\n\t' % MARK + page2(s[a:b]) + '\n'
band = ('\t<variable name="Info2A_Band"><value condition="$EXP[Aeon_VGlass]">33000000</value><value>x_deep</value></variable><!-- %s -->\n' % MARK)
if 'name="FullInfo_Page2Aeon"' in s:
    i = s.index('\t<!-- %s: Aeon / Aeon Glass player information page 2 -->' % MARK)
    j = s.index('\n\t</include>', i) + len('\n\t</include>\n')
    s = s[:i] + new + s[j:]
else:
    i = s.index('\t<include name="FullInfo_Classic">')
    s = s[:i] + new + band + s[i:]

a = s.index('<include name="FullInfo_Classic">')
b = s.index('\n\t</include>', a)
t = s[a:b]
if MARK not in t:
    # 999: Down = page 2, Up = page 1 (step / OSD unchanged)
    old_up = '<onup>ChapterOrBigStepForward</onup>'
    old_down = '<ondown>ChapterOrBigStepBack</ondown>'
    assert t.count(old_up) == 1 and t.count(old_down) == 1
    t = t.replace(old_up, '<onup condition="!String.IsEmpty(%s)">ClearProperty(fgpage,fullscreeninfo)</onup><!-- %s -->' % (PAGE, MARK))
    t = t.replace(old_down, '<ondown condition="String.IsEmpty(%s)">SetProperty(fgpage,2,fullscreeninfo)</ondown>' % PAGE)
    # page 1's lower part hides on page 2; page 2 on top of it
    k = t.index('<!-- 0.56.56 osddisc')
    t = t[:k] + '<control type="group"><visible>String.IsEmpty(%s)</visible><!-- %s: page 1 -->' % (PAGE, MARK) + t[k:]
    end = '\n\t\t</control>'
    assert t.endswith(end), repr(t[-40:])
    t = t[:-len(end)] + '</control><!-- %s: page 1 end -->\n\t\t\t<include>FullInfo_Page2Aeon</include>' % MARK + end
    s = s[:a] + t + s[b:]
io.open(P, 'w', encoding='utf-8', newline='').write(s)

w = io.open(W, encoding='utf-8').read()
w2 = w.replace('<onload condition="Skin.HasSetting(aeon.fglass)">ClearProperty(fgpage,fullscreeninfo)</onload>',
               '<onload>ClearProperty(fgpage,fullscreeninfo)</onload>')
w2 = w2.replace('<onload condition="Skin.HasSetting(aeon.fglass)">RunScript(script.aeon.helper,playerfacts)</onload>',
                '<onload>RunScript(script.aeon.helper,playerfacts)</onload>')
if w2 != w:
    io.open(W, 'w', encoding='utf-8', newline='').write(w2)
print('ok')
