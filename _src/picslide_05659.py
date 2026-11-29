# -*- coding: utf-8 -*-
"""0.56.59 picslide: Picture information over the paused slideshow (box shots 2026-11-29).
- Fusion: the slideshow's left rail ("PICTURE 1/36", the facts) ran under the info page's header; the rail hides while
  the info page is up (the page has the same facts), and the picture behind the page is dimmed so the rows read over
  a bright photo.
- Aeon Glass: the frosted details card was too clear over a bright photo; over the slideshow it gets the dark layer of
  AG_CardDense. Repeatable."""
import io
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = '0.56.59 picslide'


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, s):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='').write(s)


s = rd('SlideShow.xml')
old = '\t\t\t<height>1080</height>\n\t\t\t<visible>SlideShow.IsPaused</visible>'
if MARK not in s:
    assert s.count(old) == 1
    s = s.replace(old, '\t\t\t<height>1080</height>\n\t\t\t<visible>SlideShow.IsPaused + ![$EXP[FGS] + Window.IsVisible(pictureinfo)]</visible><!-- %s -->' % MARK)
    wr('SlideShow.xml', s)

s = rd('Includes_FGSWin.xml')
if MARK not in s:
    a = s.index('<include name="PicInfo_PageFGS">') + len('<include name="PicInfo_PageFGS">')
    s = s[:a] + ('<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><texture colordiffuse="b3000000">common/white.png</texture>'
                 '<visible>Window.IsActive(slideshow)</visible></control><!-- %s -->' % MARK) + s[a:]
    a = s.index('<include name="PicInfo_PageClassic">')
    k = s.index('<param name="color" value="$VAR[AG_Panel]"/>\n\t\t\t</include>', a)
    k = s.index('</include>', k) + len('</include>')
    s = s[:k] + ('\n\t\t\t<control type="image"><left>0</left><top>0</top><right>0</right><bottom>0</bottom><texture colordiffuse="a60c0c10">common/white.png</texture>'
                 '<visible>Window.IsActive(slideshow) + $EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]</visible></control><!-- %s -->' % MARK) + s[k:]
    wr('Includes_FGSWin.xml', s)
print('ok')
