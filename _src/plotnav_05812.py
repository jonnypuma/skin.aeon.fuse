# -*- coding: utf-8 -*-
"""0.58.12 Fusion information page (VidInfo_PageFGS): the plot box is no longer a focus stop.

User 2026-12-17: "it should not be possible to navigate to the plot box (it happens if we go down to 'In this file' and
then back up to the first information page. it now focuses on the plot instead of play, trailer etc row".
Box trace: buttons -Down-> plot 9001 -Down-> Cast / In this file (50) -Up-> plot 9001 -Up-> buttons.
Now: buttons -Down-> 50 and 50 -Up-> the button row (9000 keeps the last focused button). The plot text box
still autoscrolls (its autoscroll runs while 9001 has no focus), so a long plot can be read in full.
Only the Fusion page (between the 0.56.53 fgs video info markers); the classic page keeps its story card.
Repeatable: run after fgsinfonav_05657.py / mediasec_05659.py, before focussweep_05812.py."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_VideoInfo.xml')
A = '<!-- 0.56.53 fgs video info: begin -->'
B = '<!-- 0.56.53 fgs video info: end -->'

DOWN_OLD = ('<ondown condition="Control.IsVisible(9001)">9001</ondown>'
            '<ondown condition="!Control.IsVisible(9001) + Integer.IsGreater(Container(50).NumItems,0)">50</ondown>')
DOWN_NEW = '<ondown condition="Integer.IsGreater(Container(50).NumItems,0)">50</ondown><!-- 0.58.12 plotnav -->'
UP_OLD = '<onup condition="Control.IsVisible(9001)">9001</onup><onup condition="!Control.IsVisible(9001)">9000</onup>'
UP_NEW = '<onup>9000</onup><!-- 0.58.12 plotnav -->'


def main():
    t = io.open(P, encoding='utf-8').read()
    a = t.index(A)
    b = t.index(B, a)
    seg = t[a:b]
    n_down, n_up = seg.count(DOWN_OLD), seg.count(UP_OLD)
    seg = seg.replace(DOWN_OLD, DOWN_NEW).replace(UP_OLD, UP_NEW)
    assert seg.count(DOWN_NEW) == 9, seg.count(DOWN_NEW)   # 8 row buttons + grouplist 9000
    assert seg.count(UP_NEW) == 2, seg.count(UP_NEW)       # list 50 (film/show and set variants)
    assert '>9001</ondown>' not in seg and '>9001</onup>' not in seg
    if n_down or n_up:
        io.open(P, 'w', encoding='utf-8', newline='').write(t[:a] + seg + t[b:])
    print('plotnav: %d Down + %d Up moves changed' % (n_down, n_up))


if __name__ == '__main__':
    main()
