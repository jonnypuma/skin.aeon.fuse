# -*- coding: utf-8 -*-
"""0.59.1: the player controls of Aeon and Aeon Glass (Aeon_OSD_Classic) show what the Fused looks show:
  - the chips of the picture and sound (4K, DV P7 MEL, TrueHD Atmos 7.1) behind the line with the year and genre or the
    episode, square as everywhere in these looks (Aeon_InfoChip; Skin settings > chips "Player" switches them off),
  - the chapter ("Chapter 5 / 38") in the middle of the times, before Skippy's part (or alone).
Live TV keeps the wide line without chips. Repeatable."""
import io
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Aeon_OSD.xml')
MARK = '<!-- 0.59.1 aeonplayer -->'
CHIPS = '$EXP[Aeon_Chip_player] + !$EXP[FG_OSDLive] + !String.IsEmpty(VideoPlayer.VideoResolution)'

SUB_OLD = '''		<control type="label">
			<left>477</left>
			<top>770</top>
			<width>980</width>
			<height>40</height>
			<font>pl_ui_26</font>
			<textcolor>ddffffff</textcolor><selectedcolor>ddffffff</selectedcolor>
			<scroll>true</scroll>
			<label>$VAR[Aeon_OSD_Sub]</label>
		</control>
'''


# the line is empty for a video outside the library: no gap before the chips then
HAS_SUB = '[$EXP[Aeon_OSD_Trailer] | !String.IsEmpty(VideoPlayer.TVShowTitle) | !String.IsEmpty(VideoPlayer.Year) | !String.IsEmpty(VideoPlayer.Genre)]'


def text(width, cond):
    return ('			<control type="label"><width max="%d">auto</width><height>40</height><font>pl_ui_26</font>'
            '<textcolor>ddffffff</textcolor><selectedcolor>ddffffff</selectedcolor><scroll>true</scroll>'
            '<label>$VAR[Aeon_OSD_Sub]</label><visible>%s + %s</visible></control>\n' % (width, cond, HAS_SUB))


def chip(label, cond):
    return ('			<include content="Aeon_InfoChip"><param name="label" value="%s"/><param name="visible" value="%s + %s"/></include>\n'
            % (label, cond, CHIPS))


SUB_NEW = ('		' + MARK + '''
		<control type="grouplist">
			<left>477</left><top>768</top><width>1000</width><height>40</height>
			<orientation>horizontal</orientation><itemgap>8</itemgap><usecontrolcoords>true</usecontrolcoords>
''' + text(560, CHIPS) + text(980, '![%s]' % CHIPS) +
           '			<control type="group"><width>6</width><height>34</height><visible>%s + %s</visible></control>\n' % (CHIPS, HAS_SUB) +
           chip('$VAR[OSD_FlagResolution]', '!String.IsEmpty(VideoPlayer.VideoResolution)') +
           chip('$VAR[FG_ChipHDR]', '!String.IsEmpty(VideoPlayer.HdrType)') +
           chip('$VAR[OSD_FlagAudio]', '!String.IsEmpty(VideoPlayer.AudioCodec)') +
           '		</control>\n')

SK_A = "		<!-- Skippy (Skin settings > Behaviour): between the times, the segment playing and the time left, or the next one"
NOW = '[UPPERCASE]$INFO[Window(Home).Property(Skippy.Segment.Type)]$INFO[Window(Home).Property(Skippy.Segment.Remaining),  ·  , $LOCALIZE[31965]][/UPPERCASE]'
NEXT = '[UPPERCASE]$LOCALIZE[31126]  $INFO[Window(Home).Property(Skippy.Segment.Next.Type)]$INFO[Window(Home).Property(Skippy.Segment.Next.Start), $LOCALIZE[31966] ,][/UPPERCASE]'
CHAP = '[$EXP[OSD_HasChapters] | $EXP[OSD_HasSkChapters]] + !$EXP[FG_OSDLive]'


def piece(mx, font, color, label, cond):
    return ('			<control type="label"><width max="%d">auto</width><height>34</height><font>%s</font><textcolor>%s</textcolor>'
            '<selectedcolor>%s</selectedcolor><label>%s</label><visible>%s</visible></control>\n' % (mx, font, color, color, label, cond))


MID = ('		' + MARK + '''<!-- between the times: the chapter, then Skippy's segment playing and the time left, or the next one
		     (Skin settings > Behaviour; also inside a "Main" segment: the sidecar's mark for the episode itself) -->
		<control type="grouplist">
			<left>768</left><top>804</top><width>800</width><height>34</height>
			<orientation>horizontal</orientation><align>center</align><itemgap>14</itemgap><usecontrolcoords>true</usecontrolcoords>
			<visible>![$EXP[OSD_SeekActive] + Player.SeekEnabled]</visible>
''' + piece(300, 'pl_small_20_bold', 'ccffffff', '$VAR[FG_OSDChapter]', CHAP) +
       piece(30, 'pl_small_20', '66ffffff', '·', CHAP + ' + [$EXP[FG_SkippyNow] | $EXP[FG_SkippyNext]]') +
       piece(480, 'pl_small_20_bold', 'ffffffff', NOW, '$EXP[FG_SkippyNow]') +
       piece(480, 'pl_small_20', '99ffffff', NEXT, '$EXP[FG_SkippyNext]') + '		</control>\n')


def main():
    s = old = io.open(F, encoding='utf-8').read()
    a = s.index('<include name="Aeon_OSD_Classic">')
    b = s.index('\n\t</include>', a)
    body = s[a:b]
    if MARK in body:                    # written before: take the two blocks out again
        i = body.index('		' + MARK + '\n')
        j = body.index('\n		</control>\n', i) + len('\n		</control>\n')
        body = body[:i] + SUB_NEW + body[j:]
        i = body.index('		' + MARK + '<!-- between')
        j = body.index('\n		</control>', i) + len('\n		</control>')
        body = body[:i] + MID.rstrip('\n') + body[j:]
    else:
        assert body.count(SUB_OLD) == 1 and body.count(SK_A) == 1
        body = body.replace(SUB_OLD, SUB_NEW)
        i = body.index(SK_A)
        j = body.index('\n		</control>', i) + len('\n		</control>')
        body = body[:i] + MID.rstrip('\n') + body[j:]
    s = s[:a] + body + s[b:]
    if s != old:
        io.open(F, 'w', encoding='utf-8', newline='\n').write(s)
        print('aeonplayer: Includes_Aeon_OSD.xml')


if __name__ == '__main__':
    main()
