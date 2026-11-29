"""0.56.58 agskip: Aeon Glass player.
- Controls split like Fused Glass: the transport buttons stay on the left, the tools end at the seek line's right end
  (1860). The gap between them is one spacer per combination of shown buttons (prev/next, rewind/forward, chapters);
  Aeon keeps its 26 px gap. Width = 1383 - 94 x (transport + tools) (90 px buttons, 4 px gaps, row from 477).
- Skip dialog (1167): right edge on the seek panel's right edge (1800); with the seek bar up it sits on the panel's
  top edge (it hung 20 px past the panel and 28 px into it).
- Trickplay preview over the seek bar: 42 px higher, clear of the time bubble (they overlapped by 30 px).
Repeatable."""
import os
X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
OSD = os.path.join(X, 'Includes_Aeon_OSD.xml')
SKIP = os.path.join(X, 'Custom_1167_SkippySkip.xml')
SEEK = os.path.join(X, 'DialogSeekBar.xml')

AG = '$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]'

# 1 controls
s = open(OSD, encoding='utf-8').read()
a = s.index('<include name="Aeon_OSD_Row">'); b = s.index('\n\t</include>', a); t = s[a:b]
old = '\t\t\t\t<control type="group"><width>26</width><height>90</height></control>\n'
if 'agskip' not in t:
    assert t.count(old) == 1
    sp = ['\t\t\t\t<control type="group"><width>26</width><height>90</height><visible>!%s</visible></control>'
          '<!-- agskip: Aeon keeps the 26 px gap -->\n' % AG.replace(' + !', ' + !').join(['', ''])[0:0] if False else
          '\t\t\t\t<control type="group"><width>26</width><height>90</height><visible>![%s]</visible></control>'
          '<!-- agskip: Aeon keeps the 26 px gap -->\n' % AG]
    for pn in (0, 1):
        for se in (0, 1):
            for ch in (0, 1):
                m = 2 + 2 * pn + 2 * se
                n = 5 + ch
                w = 1383 - 94 * (m + n)
                cond = [AG, ('' if pn else '!') + '$EXP[OSD_HasPrevNext]', ('' if se else '!') + 'Player.SeekEnabled',
                        ('' if ch else '!') + '$EXP[OSD_HasChapters]']
                sp.append('\t\t\t\t<control type="group"><width>%d</width><height>90</height><visible>%s</visible></control>'
                          '<!-- agskip: Aeon Glass, %d transport + %d tools, tools end at 1860 -->\n' % (w, ' + '.join(cond), m, n))
    t = t.replace(old, ''.join(sp))
    s = s[:a] + t + s[b:]
    open(OSD, 'w', encoding='utf-8', newline='').write(s)

# 2 skip dialog
s = open(SKIP, encoding='utf-8').read()
o = '''			<animation type="WindowClose"><effect type="fade" start="100" end="0" time="200"/></animation>
			<!-- Fused Glass (0.36.0)'''
w = ('''			<animation type="WindowClose"><effect type="fade" start="100" end="0" time="200"/></animation>
			<!-- 0.56.58 agskip: Aeon Glass - right edge on the seek panel's (1800); with the seek bar up, on the panel's top edge -->
			<animation effect="slide" start="0,0" end="-20,0" time="0" condition="%s + ![Window.IsVisible(seekbar) + !$EXP[OSD_SeekBarHidden] + !Player.HasGame]">Conditional</animation>
			<animation effect="slide" start="0,0" end="-20,-68" time="0" condition="%s + Window.IsVisible(seekbar) + !$EXP[OSD_SeekBarHidden] + !Player.HasGame">Conditional</animation>
			<!-- Fused Glass (0.36.0)''' % (AG, AG))
if 'agskip' not in s:
    assert s.count(o) == 1
    s = s.replace(o, w)
    open(SKIP, 'w', encoding='utf-8', newline='').write(s)

# 3 trickplay preview
s = open(SEEK, encoding='utf-8').read()
a = s.index('<control type="group" id="94101">'); b = a + 800
o = '<left>0</left>\n\t\t\t<top>672</top>'
if '<top>672</top>' in s[a:b]:
    s = s[:a] + s[a:b].replace(o, '<left>0</left>\n\t\t\t<top>630</top><!-- 0.56.58 agskip: clear of the time bubble (806) -->', 1) + s[b:]
    assert '<top>630</top>' in s[a:b + 80]
    open(SEEK, 'w', encoding='utf-8', newline='').write(s)

# 4 the docked skip pill in the controls: ends at 1860 like the seek line and the tools (it ended at 1880)
s = open(OSD, encoding='utf-8').read()
SL = ('<animation effect="slide" start="0,0" end="-20,0" time="0" condition="%s">Conditional</animation>'
      '<!-- agskip: ends at 1860 -->' % AG)
for o in ('<left>1504</left><top>712</top>\n\t\t\t\t<visible>[$EXP[Aeon_FGlass] | Skin.HasSetting(aeon.vglass)] + !$EXP[FG_SkipGlass]</visible>',
          '<left>1460</left><top>664</top>\n\t\t\t\t<visible>[$EXP[Aeon_FGlass] | Skin.HasSetting(aeon.vglass)] + $EXP[FG_SkipGlass]</visible>'):
    if o + SL not in s:
        assert s.count(o) == 1, o
        s = s.replace(o, o + SL)
open(OSD, 'w', encoding='utf-8', newline='').write(s)
print('ok')
