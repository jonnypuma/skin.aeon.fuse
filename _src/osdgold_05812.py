"""0.58.12: gold focus on the Fusion player screens (user 2026-12-17).

- "OSD when navigating up to the timeline, change timeline's outline color to gold accent color to better show it's in
  focus": the ring round the seek bar (button 87, FG_OSD2) is fg_mark in the Fused Glass style; plain Fused Glass keeps
  its soft white ring.
- "also use gold accent around rounded cast thumbs on the osd info page": the focused cast photo ring of the player
  information screen (FG_CastItem, list 9504) is fg_mark, as on the library information pages since 0.57.7
  (ringgold_0577.py). fg_fullinfo.py writes it so too.

Repeatable: run after fg_fullinfo.py.
"""
import io
import os

SKIN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
F = os.path.join(SKIN, '1080i', 'Includes_FusedPlayer.xml')

SEEK_OLD = '<texture border="14" colordiffuse="40ffffff">fg/e14.png</texture><visible>Control.HasFocus(87)</visible>'
SEEK_NEW = '<texture border="14" colordiffuse="$VAR[FG_SeekRing]">fg/e14.png</texture><visible>Control.HasFocus(87)</visible>'
SEEK_VAR = ('<variable name="FG_SeekRing"><value condition="$EXP[FGS]">fg_mark</value><value>40ffffff</value></variable>'
            '<!-- 0.58.12 osdgold -->\n\t')
CAST_OLD = 'colordiffuse="$VAR[Aeon_Accent]">aeon/ring_cast.png</texture><visible>$PARAM[focused] + Control.HasFocus(9504)</visible>'
CAST_NEW = 'colordiffuse="fg_mark">aeon/ring_cast.png</texture><visible>$PARAM[focused] + Control.HasFocus(9504)</visible>'


def main():
    s = io.open(F, encoding='utf-8').read()
    before = s
    s = s.replace(SEEK_OLD, SEEK_NEW).replace(CAST_OLD, CAST_NEW)
    if '<variable name="FG_SeekRing">' not in s:
        a = s.index('<include name="FG_OSD2">')
        s = s[:a] + SEEK_VAR + s[a:]
    assert s.count(SEEK_NEW) == 1 and s.count(CAST_NEW) == 1, 'pieces not found'
    assert s.count('<variable name="FG_SeekRing">') == 1
    if s != before:
        io.open(F, 'w', encoding='utf-8', newline='').write(s)
    print('osdgold:', 'changed' if s != before else 'as is')


if __name__ == '__main__':
    main()
