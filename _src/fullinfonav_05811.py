# -*- coding: utf-8 -*-
"""0.58.11 the player information screen (Fused Glass / Fused Glass style), the user 2026-12-15 on the box:
"the episode list should show watched status and progress if started etc too. also it is missing chevrons and
navigation information" and "trying to click OK on actor does not bring up actor information, timeline etc".

- OK on the cast row (list 9504) opens the person page: written in _src/fg_fullinfo.py itself
  (RunScript(script.aeon.helper,person,player), helper 0.3.148).
- The season list (9502) opens on the episode playing: SetFocus(9502,<aeon.pf.seasonpos>,absolute) (helper 0.3.148
  playerfacts publishes the row).
- Overview: a down chevron in the foot (there is a second page), left / right chevrons at the ends of the cast row when
  it scrolls, and "OK Person" in the foot hints while the cast row has the focus.
- Episodes sorted by number (sortby="episode"), the watched tick drawn with aeon/icons/check.png (no font has the
  check mark: it drew a box).
- The focused episode playing keeps the dark ink on the white bar (selectedcolor = textcolor on the season rows).
- File and season page (the Fused Glass style's FGS_FileSeason and the other looks' FG_FullInfoPage2_Classic): a resume
  bar under the thumb of an episode started, a watched tick (the classic row had none), up / down chevrons when the
  season has more rows than fit, and foot hints (Up Overview, OK Play, Back Close) on the Fused Glass style page.

Run AFTER _src/fg_fullinfo.py and _src/fgsfileseason_05653.py (they rewrite these blocks). Repeatable: every insert
carries the mark fullinfonav_05811 and is skipped when there."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '1080i')
PLAYER = os.path.join(D, 'Includes_FusedPlayer.xml')
FGSWIN = os.path.join(D, 'Includes_FGSWin.xml')
MARK = 'fullinfonav_05811'

BOUNCE = ('<animation effect="slide" start="0,0" end="0,5" time="900" tween="sine" easing="inout" loop="true" '
          'reversible="false" condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation>')


def chev(x, y, way, vis, size=24, bounce=False):
    return ('<control type="image"><!-- %s --><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<aspectratio>keep</aspectratio><texture colordiffuse="bfffffff">aeon/icons/chevron_%s.png</texture>'
            '<visible>%s</visible>%s</control>' % (MARK, x, y, size, size, way, vis, BOUNCE if bounce else ''))


def key(label, vis=''):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="button"><width min="40" max="200">auto</width><height>26</height><label>[B][UPPERCASE]%s[/UPPERCASE][/B]</label>'
            '<font>pl_cap_12</font><textoffsetx>9</textoffsetx><align>center</align><aligny>center</aligny><textcolor>ffffffff</textcolor>'
            '<disabledcolor>ffffffff</disabledcolor><texturenofocus border="8" colordiffuse="59ffffff">fg/e8.png</texturenofocus>'
            '<texturefocus border="8" colordiffuse="59ffffff">fg/e8.png</texturefocus><enable>false</enable>%s</control>' % (label, v))


def word(label, vis=''):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="label"><width max="400">auto</width><height>26</height><aligny>center</aligny><font>pl_small_20</font>'
            '<textcolor>99ffffff</textcolor><label>%s</label>%s</control>' % (label, v))


def resume_bar(x, y, w):
    return ('<control type="progress"><!-- %s --><left>%d</left><top>%d</top><width>%d</width><height>5</height><info>ListItem.PercentPlayed</info>'
            '<texturebg colordiffuse="99000000">common/white.png</texturebg><lefttexture /><midtexture colordiffuse="fg_mark">common/white.png</midtexture>'
            '<righttexture /><visible>ListItem.IsResumable + !ListItem.IsPlaying</visible></control>' % (MARK, x, y, w))


def tick(x, y):
    return ('<control type="image"><!-- %s --><left>%d</left><top>%d</top><width>24</width><height>24</height><texture colordiffuse="a6000000">fg/circle.png</texture>'
            '<visible>Integer.IsGreater(ListItem.PlayCount,0)</visible></control>'
            '<control type="image"><left>%d</left><top>%d</top><width>16</width><height>16</height><texture colordiffuse="e6ffffff">aeon/icons/check.png</texture>'
            '<visible>Integer.IsGreater(ListItem.PlayCount,0)</visible></control>'
            % (MARK, x, y, x + 4, y + 4))


TICK_LABEL = ('<control type="label"><left>144</left><top>21</top><width>24</width><height>24</height><align>center</align><aligny>center</aligny>'
              '<font>st_small_20_bold</font><textcolor>ffffffff</textcolor><label>\u2713</label><visible>Integer.IsGreater(ListItem.PlayCount,0)</visible></control>')
TICK_IMAGE = ('<control type="image"><left>148</left><top>25</top><width>16</width><height>16</height><texture colordiffuse="e6ffffff">aeon/icons/check.png</texture>'
              '<visible>Integer.IsGreater(ListItem.PlayCount,0)</visible></control>')
SEASON = '<content target="videos">$VAR[FG_InfoSeasonPath]</content>'
SEASON_SORTED = '<content target="videos" sortby="episode" sortorder="ascending">$VAR[FG_InfoSeasonPath]</content>'



SEASONPOS = 'SetFocus(9502,$INFO[Window(Home).Property(aeon.pf.seasonpos)],absolute)'


def player(s):
    # the season list opens on the episode playing, the episodes in their order (the database order put E8 before E7)
    s = s.replace('>SetFocus(9502)<', '>%s<' % SEASONPOS).replace(SEASON, SEASON_SORTED)
    if MARK in s:
        return s
    # overview, cast as photos: chevrons at the ends of the cast row, OK Person in the foot, the down chevron
    a = s.index('<control type="list" id="9504">')
    e = s.index('</control>', s.index('</focusedlayout>', a)) + len('</control>')
    s = s[:e] + (chev(100, 829, 'left', 'Container(9504).HasPrevious', 20) +
                 chev(1798, 829, 'right', 'Container(9504).HasNext', 20)) + s[e:]
    foot = '<control type="grouplist"><left>136</left><top>996</top>'
    f = s.index(foot, a)
    down = s.index(key('$ADDON[skin.aeon.fuse 32488]'), f)
    s = s[:down] + key('$LOCALIZE[186]', 'Control.HasFocus(9504)') + word('$ADDON[skin.aeon.fuse 32894]', 'Control.HasFocus(9504)') + s[down:]
    end = s.index('\n', f)
    s = s[:end] + chev(948, 1000, 'down', 'true', 24, True) + s[end:]
    # overview, cast as chips: the down chevron
    c = s.index('<!-- overview: cast as chips (default) -->')
    f = s.index(foot, c)
    assert f < a, 'chips foot not before the photo row'
    end = s.index('\n', f)
    s = s[:end] + chev(948, 1000, 'down', 'true', 24, True) + s[end:]
    # classic second page: tick + resume bar on the row, chevrons on the list
    r = s.index('<include name="FG_SeasonRow">')
    t = s.index('</control>', s.index('fg/m128x72.png', r)) + len('</control>')
    s = s[:t] + resume_bar(8, 79, 128) + tick(108, 16) + s[t:]
    k = s.index('<include name="FG_FullInfoPage2_Classic">')
    l2 = s.index('<control type="list" id="9502">', k)
    e = s.index('</control>', s.index('</focusedlayout>', l2)) + len('</control>')
    s = s[:e] + chev(1472, 296, 'up', 'Container(9502).HasPrevious', 24) + chev(1472, 970, 'down', 'Container(9502).HasNext', 24) + s[e:]
    return s


def selected_ink(blk):
    """Kodi marks the episode playing as selected and draws its row labels in <selectedcolor> (white by default): on
    the white focus bar the focused playing row lost its text (user 2026-12-15: "the focused now playing episode needs
    inverted font color"). Every label of the season list keeps its own colour when selected."""
    a = blk.index('<control type="list" id="9502">')
    e = blk.index('</focusedlayout></control>', a)
    part = re.sub(r'<textcolor>([^<]+)</textcolor>(?!<selectedcolor>)', r'<textcolor>\1</textcolor><selectedcolor>\1</selectedcolor>', blk[a:e])
    return blk[:a] + part + blk[e:]


def fgswin(s):
    a = s.index('<include name="FGS_FileSeason">')
    b = s.index('</control></include><variable name="FGS_FSFanart">', a)   # it holds <include>s of its own
    blk = selected_ink(s[a:b].replace(SEASON, SEASON_SORTED).replace(TICK_LABEL, TICK_IMAGE))
    if MARK in blk:
        return s[:a] + blk + s[b:]
    thumb = 'fg/m128x72.png">$INFO[ListItem.Art(thumb)]</texture></control>'
    assert blk.count(thumb) == 2
    blk = blk.replace(thumb, thumb + resume_bar(14, 100, 160))
    lst = blk.index('<control type="list" id="9502">')
    end = blk.index('</focusedlayout></control>', lst) + len('</focusedlayout></control>')
    blk = blk[:end] + chev(1428, 160, 'up', 'Container(9502).HasPrevious', 24) + chev(1428, 918, 'down', 'Container(9502).HasNext', 24) + blk[end:]
    hints = ('<control type="grouplist"><!-- %s --><left>120</left><top>946</top><width>900</width><height>26</height><orientation>horizontal</orientation><itemgap>10</itemgap>'
             % MARK + key('$ADDON[skin.aeon.fuse 32487]') + word('$ADDON[skin.aeon.fuse 32479]') +
             key('$LOCALIZE[186]', 'Control.HasFocus(9502)') + word('$LOCALIZE[31278]', 'Control.HasFocus(9502)') +
             key('$LOCALIZE[31245]') + word('$LOCALIZE[15067]') + '</control>')
    t = blk.index('<label>$INFO[Player.Time]</label>')
    t = blk.rindex('<control type="label">', 0, t)
    blk = blk[:t] + hints + blk[t:]
    return s[:a] + blk + s[b:]


def run(path, fn):
    raw = io.open(path, encoding='utf-8', newline='').read()
    new = fn(raw)
    if new != raw:
        io.open(path, 'w', encoding='utf-8', newline='').write(new)
    return new != raw


def main():
    print('player info:', 'changed' if run(PLAYER, player) else 'as is')
    print('fgs file and season:', 'changed' if run(FGSWIN, fgswin) else 'as is')


if __name__ == '__main__':
    main()
