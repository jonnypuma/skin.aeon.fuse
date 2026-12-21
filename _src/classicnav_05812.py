# -*- coding: utf-8 -*-
"""0.58.12 the user's canvas notes, 2026-12-17 (Extras board, Aeon / Aeon Glass / Fused Glass information page):
"No reason for tag/plot box to be focusable" and "no need for this box to be focusable (no vertical white highlight bar
to the left)" (the "In this file" card). Fusion got the same plot rule this morning (plotnav_05812.py).

Classic video information page (VidInfo_PageClassic, everything outside the Fusion markers in Includes_VideoInfo.xml):
  - the plot (9001) is no focus stop: Down from the buttons goes to the cast row (50). The page slides up for the cast
    row with "In this file" above it, so nothing is lost; the plot keeps scrolling by itself.
  - "In this file" (9309) loses its white focus bar and is a stop only when the film has no cast row (else nothing
    would bring the card into view); Up from the cast row goes back to the buttons.
Music information passes its own Down params and is not touched. Repeatable; run after mediasec_05659.py."""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, '..', '1080i', 'Includes_VideoInfo.xml'))
B, E = '<!-- 0.56.53 fgs video info: begin -->', '<!-- 0.56.53 fgs video info: end -->'
M = '<!-- 0.58.12 classicnav -->'
CAST = 'Integer.IsGreater(Container(50).NumItems,0)'
EDITS = [
    # buttons (VidInfo_ButtonNav and VidInfo_Button defaults; the video page's buttons use them, music passes its own)
    ('<param name="down1">9001</param>', '<param name="down1">50</param>' + M, 2),
    # the button row
    ('<ondown condition="Control.IsVisible(9001)">9001</ondown>\n\t\t\t<ondown condition="!Control.IsVisible(9001) + %s">50</ondown>' % CAST,
     '<ondown condition="%s">50</ondown>%s\n\t\t\t<ondown condition="!%s + Control.IsVisible(9309)">9309</ondown>' % (CAST, M, CAST), 1),
    # the two cast rows: Up = the buttons
    ('<onup condition="Control.IsVisible(9309)">9309</onup>\n\t\t\t\t<onup condition="!Control.IsVisible(9309) + Control.IsVisible(9001)">9001</onup>\n'
     '\t\t\t\t<onup condition="!Control.IsVisible(9309) + !Control.IsVisible(9001)">9000</onup>',
     '<onup>9000</onup>' + M, 2),
    # In this file: Up = the buttons; Down only reached without a cast row
    ('<onup condition="Control.IsVisible(9001)">9001</onup><onup condition="!Control.IsVisible(9001)">9000</onup>', '<onup>9000</onup>' + M, 1),
    # its white bar
    ('<control type="image"><left>0</left><top>0</top><width>6</width><height>396</height><texture colordiffuse="$VAR[AG_Accent]">common/white.png</texture><visible>Control.HasFocus(9309)</visible></control>',
     M, 1),
]


def main():
    s = io.open(P, encoding='utf-8').read()
    b, e = s.index(B), s.index(E)
    head, fgs, tail = s[:b], s[b:e], s[e:]
    done = 0
    for old, new, n in EDITS:
        got = head.count(old) + tail.count(old)
        if got == 0 and (head.count(new) + tail.count(new)) >= n:
            continue
        assert got == n, (old[:60], got, n)
        head, tail = head.replace(old, new), tail.replace(old, new)
        done += got
    c = head + tail
    left = [x for x in ('>9001</on', '"9001"') if x in c.replace('<onleft>9001</onleft>', '').replace('<onright>9001</onright>', '').replace('<onback>9001</onback>', '')]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(head + fgs + tail)
    print('changed %d, moves into 9001 left: %s' % (done, left))


if __name__ == '__main__':
    main()
