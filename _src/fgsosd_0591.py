# -*- coding: utf-8 -*-
"""The player controls of the Fusion style: design B "Edge bar" with its small seek bar and the trickplay picture.
0.59.1 was design F "Edge bar large" (360 high, two rows of buttons); the user on 2026-12-29: "feels and looks too big. i
think perhaps the B Edge bar mockup is a better look but keep the vignette and movie tagline, plotline, director, cast.
also add spinning discart coming out the top of the poster". So since 0.59.3 the bar is 234 high (small: 114), one row of
12 buttons with the name of the one in focus in the middle (mockup skin.glass/mockups/fusion-player, boards B, BSeek,
BSkip, BTool, BSmall, BSmallPause; the user moved the text to x 38, its lower edge to y 588, on the canvas).

Written: 1080i/Includes_FusionPlayer.xml (FGS_OSD, FGS_SeekSmall, FGS_Trick, FGO_* variables) and three small images.
Changed: Includes.xml (the file), Includes_Aeon_OSD.xml (Aeon_OSD picks FGS_OSD in Fusion), DialogSeekBar.xml (Fusion
gets its own small bar and picture), Custom_1167_SkippySkip.xml (the skip button stands on the small bar),
Includes_FusedPlayer.xml (Aeon_OSDDisc: on in Fusion while nothing is chosen), Font.xml (ui_30, ui_26_tall and title_40 in
every font set), the settings rows 9897 (plot) and 9725 (disc art) on the Seek bar / OSD page.
The ids, actions and conditions of the buttons are those of FG_OSDRow (_src/fg_osdrow.py): 600-612, 70043-70055, 87
the time line, 88 the skip button, 200 the buttons' group. Every place in the row stays; a button that does not
apply is dimmed and disabled, and Kodi steps over it (it follows the disabled button's own Left / Right).
Run after fg_osdrow.py and strings_0593_fgsosd.py; then press_0582.py, changedmarks_0573.py, skin_previews.py, ok_only.py
and clipfix_05812.py. Repeatable."""
import io
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.dirname(HERE)
D = os.path.join(SKIN, '1080i')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(SKIN, '..', 'script.aeon.helper', 'resources', 'lib'))
import settings_rows as sr                      # noqa: E402

OUT = 'Includes_FusionPlayer.xml'
MARK = '<!-- fgsosd_0591 -->'
T, TS = 846, 966                                # top edge of the bar: the controls (234 high), the small seek bar (114 high)
PW, PS = 156, 76                                # the poster's width there; both flush in the corner
CW, TOOLX = 110, 1260                           # a button's width; the second six buttons start here, up to the right edge
DIM = '4dffffff'                                # a button that does not apply
HAIR, SOFT, RULE = '26ffffff', '17ffffff', '52ffffff'
FROST = '$VAR[FGO_Frost]'
NOPOST = 'Skin.HasSetting(aeon.osd.noposter)'
LIVE = '$EXP[FG_OSDLive]'
SEEKABLE, PREVNEXT = 'Player.SeekEnabled', '$EXP[OSD_HasPrevNext]'
PAUSABLE = '[!$EXP[FG_OSDLive] | Player.PauseEnabled | Player.Paused | PVR.IsTimeShift]'
S_ROW, S_HELP, S_SKIPS, S_DISC = 32939, 32940, 32941, 32942
ROW, AFTER, TEMPLATE, LIST = 9897, 9537, 9537, 9784
LONG = 98971            # visible while the plot has more than its four lines (vignette)
END = 1896              # the times end here (0.59.5, 24 from the edge like the title from the poster; was 1860); the skip button too
PROBE, PROBES = 98900, []                       # fit(): its unseen measuring boxes, one set per bar


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wr(p, t):
    io.open(p, 'w', encoding='utf-8', newline='').write(t)


def addon(n):
    return '$ADDON[skin.aeon.fuse %d]' % n


# ------------------------------------------------------------------ small writers
def vis(*c):
    return ''.join('<visible>%s</visible>' % x for x in c if x)


def img(l, t, w, h, col, tex='common/white.png', v='', extra=''):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s<texture colordiffuse="%s">%s</texture>%s</control>'
            % (l, t, w, h, extra, col, tex, vis(v)))


def shade(t, h, a, up=False):
    """black from the screen's edge to nothing (scrim_t / scrim_b end long before their box does)"""
    x = img(0, t, 1920, h, a + '000000', 'fg/fgs_fade.png')
    return x.replace('<texture ', '<texture flipy="true" ') if up else x


def art(l, t, w, h, info, v='', how='scale'):
    a = '<aspectratio scalediffuse="false">scale</aspectratio>' if how == 'scale' else '<aspectratio align="%s" aligny="center">keep</aspectratio>' % how
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s<texture background="true">%s</texture>%s</control>'
            % (l, t, w, h, a, info, vis(v)))


def icon(l, t, s, tex, col, v=''):
    return img(l, t, s, s, col, tex, v, '<aspectratio>keep</aspectratio>')


def lab(l, t, w, h, text, font, col='ffffffff', align='left', v='', scroll=False):
    ws = w if isinstance(w, str) else '<width>%d</width>' % w
    return ('<control type="label"><left>%d</left><top>%d</top>%s<height>%d</height><align>%s</align><aligny>center</aligny><font>%s</font>'
            '<textcolor>%s</textcolor><selectedcolor>%s</selectedcolor>%s<label>%s</label>%s</control>'
            % (l, t, ws, h, align, font, col, col, '<scroll>true</scroll>' if scroll else '', text, vis(v)))


def auto(mx, h, text, font, col='ffffffff', v='', scroll=False):
    return lab(0, 0, '<width max="%d">auto</width>' % mx, h, text, font, col, 'left', v, scroll)


def fit(mx, h, text, font, col='ffffffff', v=''):
    """a text as wide as itself, mx at most, that scrolls for as long as it is too long (0.59.5). A label with <scroll> does not:
    Kodi 22 stops it after three rounds, and for good, because the player's windows stay in memory: from then on every long title
    was cut off with dots until Kodi restarted (the user). A fadelabel goes on, but has a fixed width. So an unseen text box of
    the same width tells whether the text fits (its scroll bar is only "visible" when it needs a second line): the label when
    it does, the fadelabel when not. The boxes go where PROBES is written, in the same window. Not for the small bar: Kodi's seek
    bar window drops the message between box and scroll bar (CGUIDialogSeekBar::OnMessage), so every text would count as too long."""
    i = PROBE + len(PROBES)
    size = int(re.search(r'_(\d+)', font).group(1))
    PROBES.append('<control type="textbox"><width>%d</width><height>%d</height><font>%s</font><textcolor>00ffffff</textcolor><label>%s</label><pagecontrol>%d</pagecontrol>%s</control>'
                  '<control type="scrollbar" id="%d"><width>1</width><height>8</height><orientation>vertical</orientation><showonepage>false</showonepage><texturesliderbackground />'
                  '<texturesliderbar /><texturesliderbarfocus /><textureslidernib /><textureslidernibfocus />%s</control>' % (mx, round(size * 1.6), font, text, i, vis(v), i, vis(v)))
    both_ = lambda c: '[%s] + %s' % (v, c) if v else c
    return (auto(mx, h, text, font, col, both_('!Control.IsVisible(%d)' % i)) +
            '<control type="fadelabel"><width>%d</width><height>%d</height><aligny>center</aligny><font>%s</font><textcolor>%s</textcolor><scrollout>false</scrollout><pauseatend>2500</pauseatend>'
            '<label>%s</label>%s</control>' % (mx, h, font, col, text, vis(both_('Control.IsVisible(%d)' % i))))


def probes(l, t):
    """the measuring boxes of the bar just written. The fade makes them unseen: a clear text colour alone does not, a [COLOR] in
    the text shows through it"""
    x = group(l, t, ''.join(PROBES), '', '<animation effect="fade" start="0" end="0" time="0" condition="true">Conditional</animation>')
    del PROBES[:]
    return x


def rule(h, v='', s=32):
    """a hairline between two facts of a row h high"""
    return img(0, (h - s) // 2, 1, s, RULE, v=v)


def row(l, t, w, h, items, align='left', gap=28, v=''):
    return ('<control type="grouplist"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><orientation>horizontal</orientation>'
            '<align>%s</align><itemgap>%d</itemgap><usecontrolcoords>true</usecontrolcoords>%s%s</control>' % (l, t, w, h, align, gap, vis(v), ''.join(items)))


def group(l, t, inner, v='', extra='', w=0, h=0):
    size = '<width>%d</width><height>%d</height>' % (w, h) if w else ''
    return '<control type="group"><left>%d</left><top>%d</top>%s%s%s%s</control>' % (l, t, size, vis(v), extra, inner)


FADE = '<animation effect="fade" start="0" end="100" time="200">Visible</animation><animation effect="fade" start="100" end="0" time="150">Hidden</animation>'


# ------------------------------------------------------------------ the time line on the bar's top edge
def timeline(b, t, w, lit):
    """12 px line at t, square; what is left 26 %, a 4 px gap at every chapter, a 6 x 28 marker (gold when lit)"""
    o = [img(0, 0, w, 12, '42ffffff')]
    for info, v in (('Player.SeekBar', '!' + LIVE), ('PVR.EpgEventProgress', LIVE)):
        o.append('<control type="progress"><width>%d</width><height>12</height><texturebg colordiffuse="00ffffff">common/white.png</texturebg>'
                 '<midtexture subpixel="true" colordiffuse="ffffffff">common/white.png</midtexture><info>%s</info>%s</control>' % (w, info, vis(v)))
    # Kodi draws the range ends half their height lower than the control's top: -6 puts them on the line
    for info, v in (('Player.Chapters', '$EXP[OSD_HasChapters]'), ('Window(Home).Property(aeon.sk.ranges)', '$EXP[OSD_HasSkChapters]')):
        o.append('<control type="ranges"><top>-6</top><width>%d</width><height>12</height><texturebg></texturebg><lefttexture /><midtexture subpixel="true" />'
                 '<righttexture subpixel="true" colordiffuse="fg_gapcol">fg/fgs_gap4.png</righttexture><info>%s</info>%s</control>' % (w, info, vis(v)))
    for col, v in (('$VAR[FG_SeekRing]', lit), ('ffffffff', '!' + lit)):
        o.append('<control type="slider"><description>marker only (nothing navigates to it)</description><left>0</left><top>-8</top><width>%d</width><height>28</height>'
                 '<info>Player.SeekBar</info><texturesliderbar>fg/fgs_mark28_bg.png</texturesliderbar><textureslidernib colordiffuse="%s">fg/fgs_mark28.png</textureslidernib>'
                 '<textureslidernibfocus colordiffuse="%s">fg/fgs_mark28.png</textureslidernibfocus>%s</control>' % (w, col, col, vis('Player.SeekEnabled + !%s + %s' % (LIVE, v))))
    return group(b, t, ''.join(o))


def frame(l, t, w, h, col, v, s=3):
    return ''.join(img(x, y, a, c, col, v=v) for x, y, a, c in ((l, t, w, s), (l, t + h - s, w, s), (l, t + s, s, h - 2 * s), (l + w - s, t + s, s, h - 2 * s)))


# ------------------------------------------------------------------ the buttons
def on(i):
    return 'Control.HasFocus(%d)' % i


# id: (icon, name, onclick actions, enabled when, size)
TRANS = {
    600: ('aeon/icons/prev.png', '$LOCALIZE[31121]', ['PlayerControl(Previous)'], PREVNEXT),
    601: ('aeon/icons/rewind.png', '$LOCALIZE[31122]', ['PlayerControl(Rewind)'], SEEKABLE),
    602: ('$VAR[Aeon_OSD_Play]', '$VAR[Aeon_OSD_LblPlay]', ['PlayerControl(Play)'], PAUSABLE),
    603: ('aeon/icons/stop.png', '$LOCALIZE[31124]', ['PlayerControl(Stop)'], ''),
    606: ('aeon/icons/forward.png', '$LOCALIZE[31125]', ['PlayerControl(Forward)'], SEEKABLE),
    607: ('aeon/icons/next.png', '$LOCALIZE[31126]', ['PlayerControl(Next)'], PREVNEXT),
    610: ('aeon/icons/chevron_down.png', '$LOCALIZE[19029] -', ['Action(ChannelDown)'], ''),
    611: ('aeon/icons/chevron_up.png', '$LOCALIZE[19029] +', ['Action(ChannelUp)'], ''),
    612: ('rec', '$LOCALIZE[264]', ['PlayerControl(Record)'], ''),
    70053: ('aeon/icons/sidebar.png', '$LOCALIZE[19069]', ['SetProperty(aeon.guide.osd,1,home)', 'Dialog.Close(all,true)', 'ActivateWindow(TVGuide)'], ''),
}
CHAP = '$EXP[OSD_HasChapters]'
TINY = 'System.AddonIsEnabled(script.tinyppi)'
# id: (icon, name, value, actions, enabled when, icon size)
TOOLS = {
    70046: ('aeon/icons/subtitles.png', '$LOCALIZE[31347]', '$VAR[FGO_Subs]', ['ActivateWindow(osdsubtitlesettings)'], '', 38),
    70049: ('aeon/icons/audio.png', '$LOCALIZE[31348]', '$VAR[FGO_Audio]', ['ActivateWindow(osdaudiosettings)'], '', 38),
    70048: ('aeon/icons/tv.png', '$LOCALIZE[31349]', '$VAR[OSD_FlagResolution]$VAR[FG_ChipHDR, · ,]', ['ActivateWindow(osdvideosettings)'], '', 38),
    70044: ('aeon/icons/chapters.png', '$LOCALIZE[21396]', '$VAR[FGO_Chapter]', ['ActivateWindow(videobookmarks)'], CHAP, 38),
    70043: ('aeon/icons/info.png', '$LOCALIZE[31573]', '', ['Action(Info,fullscreenvideo)'], '', 38),
    70051: ('common/aeon_ic_stats.png', addon(32757), '', ['Action(PlayerProcessInfo)'], '', 38),
    70052: ('aeon/icons/ppi.png', addon(32757), '', ['CancelAlarm(osd_timeout,true)', 'RunScript(script.tinyppi,dialog)'], '', 54),
    70054: ('aeon/icons/lines.png', '$LOCALIZE[19019]', '$INFO[VideoPlayer.ChannelName]', ['ActivateWindow(pvrosdchannels)'], '', 38),
    70055: ('aeon/icons/layers.png', '$LOCALIZE[19146]', '$INFO[VideoPlayer.ChannelGroup]', ['SetProperty(aeon.osdch.groups,1,home)', 'ActivateWindow(pvrosdchannels)'], '', 38),
}
ROW1, ROW1L = [600, 601, 602, 603, 606, 607], [610, 602, 603, 611, 612, 70053]
ROW2, ROW2L = [70046, 70049, 70048, 70044, 70043, 7005], [70046, 70049, 70054, 70055, 70043, 7005]       # 7005: 70052 with tinyPPI, else 70051
BTN, BTNL = ROW1 + ROW2, ROW1L + ROW2L


def both(a, b):
    return ' + '.join(x for x in (a, b) if x)


def tag(name, target, cond=''):
    """navigation to target under cond; 7005 is the player info button there is"""
    if target == 7005:
        return tag(name, 70052, both(cond, TINY)) + tag(name, 70051, both(cond, '!' + TINY))
    return '<%s%s>%s</%s>' % (name, ' condition="%s"' % cond if cond else '', target, name)


def sides(i, normal, live):
    o = ''
    for name, step in (('onleft', -1), ('onright', 1)):
        for cells, c in ((normal, '!' + LIVE), (live, LIVE)):
            if i in cells:
                k = cells.index(i)
                alone = i not in (live if cells is normal else normal)
                o += tag(name, cells[(k + step) % 12], '' if alone else c)
    return o


def nav(i):
    """Left / Right walk the twelve buttons (and around), Up is the time line, Down the chapters"""
    return (sides(7005 if i in (70051, 70052) else i, BTN, BTNL) + '<onup condition="Player.SeekEnabled">87</onup><onup condition="!Player.SeekEnabled">noop</onup>'
            '<ondown condition="%s">ActivateWindow(videobookmarks)</ondown><ondown condition="!%s">noop</ondown>' % (CHAP, CHAP))


def button(i, w, h, acts, need, nav):
    return ('<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label>'
            '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus><texturenofocus />'
            '%s%s%s</control>' % (i, w, h, ''.join('<onclick>%s</onclick>' % a for a in acts), nav, '<enable>%s</enable>' % need if need else ''))


FLAG = '!Skin.HasSetting(aeon.osd.noflags) + System.AddonIsEnabled(resource.images.languageflags.rounded) + !String.IsEmpty(VideoPlayer.AudioLanguage)'
H = 119                                          # the button row's height


def cell(i, x, first, shift=0):
    """a button: its icon in the middle; its name stands in the middle of the row (here())"""
    if i in TRANS:
        tex, name, acts, need = TRANS[i]
        s, key = 40, i
    else:
        tex, name, value, acts, need, s = TOOLS[i]
        key = 7005 if i in (70051, 70052) else i
    only = '' if key in BTN and key in BTNL else (LIVE if key in BTNL else '!' + LIVE)
    if key == 7005:
        only = TINY if i == 70052 else '!' + TINY
    f, n = on(i), '!' + on(i)
    o = ['' if first else img(0, 0, 1, H, SOFT), button(i, CW, H, acts, need, nav(i))]
    if tex == 'rec':
        s, l, u = 28, (CW - 28) // 2, (H - 28) // 2
        o += [icon(l, u, s, 'fg/circle.png', 'ffe5484d', n), icon(l + 2, u, s, 'fg/circle.png', 'ffe5484d', f)]
    else:
        l, u, flag = (CW - s) // 2, (H - s) // 2, i == 70049
        o += [icon(l, u, s, tex, 'd1ffffff', both(need, n)), icon(l, u, s, tex, DIM, '!' + need) if need else '',
              icon(l + 2, u, s, tex, 'ffffffff', f + (' + ![%s]' % FLAG if flag else ''))]
        if flag:                                 # the rounded flag of the language you hear, while the button has the focus
            o.append('<control type="image"><left>%d</left><top>%d</top><width>44</width><height>44</height><aspectratio>keep</aspectratio>'
                     '<texture>$INFO[VideoPlayer.AudioLanguage,resource://resource.images.languageflags.rounded/,.png]</texture>%s</control>' % ((CW - 44) // 2 + 2, (H - 44) // 2, vis(f + ' + ' + FLAG)))
    move = '<animation effect="slide" end="%d,0" time="0" condition="%s">Conditional</animation>' % (-shift, LIVE) if shift else ''
    return group(x, 0, ''.join(o), only, move, CW, H)


SHORT = (70046, 70054, 70055)                    # their name may be long (subtitles, channels, groups): less room for the value


def here(l, w):
    """the middle of the row: the name of the button in focus and what is on now"""
    said = [i for i in TOOLS if TOOLS[i][2]]
    foc = lambda ids: '[%s]' % ' | '.join(on(i) for i in ids)
    items = [fit(410, H, '[UPPERCASE][B]$VAR[FGO_Here][/B][/UPPERCASE]', 'pl_ui_24_bold', v='!' + foc(said)),
             fit(190, H, '[UPPERCASE][B]$VAR[FGO_Here][/B][/UPPERCASE]', 'pl_ui_24_bold', v=foc(said)),
             rule(H, foc(said), 24),
             fit(180, H, '$VAR[FGO_HereOn]', 'pl_ui_24', 'ccffffff', foc(SHORT)),
             fit(255, H, '$VAR[FGO_HereOn]', 'pl_ui_24', 'ccffffff', foc([i for i in said if i not in SHORT]))]
    return row(l + 16, 0, w - 32, H, items, 'center', 20)


# ------------------------------------------------------------------ the controls
# the widest "44:44 / -44:44" is 173; from an hour on Kodi writes "04:44:44 / -04:44:44": 248. Player.Duration(h), not (hours):
# Kodi rounds that one up, so a 47 minute episode got the wide field
LONGTIME = '[Integer.IsGreater(Player.Duration(h),0) | String.IsEqual(Skin.String(aeon.seektime),ends)]'
TIMES = ((LONGTIME, 252), ('!' + LONGTIME, 176))


def times(h):
    """now / total (or -left, or the end, as chosen); fixed widths, so nothing beside it moves every second"""
    return [lab(0, 0, w, h, '$VAR[FGO_Time]', 'pl_ui_24_bold', align='right', v='!%s + %s' % (LIVE, c)) for c, w in TIMES] + [
            auto(320, h, '$INFO[VideoPlayer.StartTime][COLOR 99ffffff]$INFO[VideoPlayer.EndTime, – ][/COLOR]', 'pl_ui_24_bold', v=LIVE)]


def facts(h, small):
    """title | year | chapter; an episode: title | code | chapter; Live TV: programme | channel | LIVE. The same in both bars,
    so nothing moves when the small one grows. What Skippy or the player has to say at the right pushes the chapter out."""
    c = 'bdffffff'
    f = 'pl_ui_30'
    ep = '!String.IsEmpty(VideoPlayer.TVShowTitle) + !String.IsEmpty(VideoPlayer.Episode)'
    film = '![%s] + !%s' % (ep, LIVE)
    slot = '' if small else '$EXP[FGO_HasSlot]'
    has = '$EXP[FGO_HasChapter]'
    ch = both(has, '!' + slot if slot else '')
    run = (lambda mx, h_, text, font, col='ffffffff', v='': auto(mx, h_, text, font, col, v, True)) if small else fit
    title = lambda mx, v: run(mx, h, '$VAR[FG_OSDCardTitle]', 'pl_serif_30', v=v)
    free = both('!' + LIVE, '!' + slot if slot else '')
    it = [title(480, '[%s | %s]' % (LIVE, slot) if slot else LIVE), title(760, '%s + !%s' % (free, has)),
          title(500, '%s + %s + %s' % (free, has, ep)), title(560, '%s + %s + ![%s]' % (free, has, ep))]
    trailer = '$EXP[Aeon_OSD_Trailer]'
    year = film + ' + !%s + !String.IsEmpty(VideoPlayer.Year)' % trailer
    it += [rule(h, trailer), auto(300, h, '$LOCALIZE[20410]', f, c, trailer), rule(h, year), auto(120, h, '$INFO[VideoPlayer.Year]', f, c, year),
           rule(h, ep + ' + !' + LIVE), auto(200, h, '$VAR[OSD_EpisodeCode]', f, c, ep + ' + !' + LIVE),
           rule(h, LIVE + ' + !String.IsEmpty(VideoPlayer.ChannelName)'), run(320, h, '$INFO[VideoPlayer.ChannelName]', f, c, LIVE + ' + !String.IsEmpty(VideoPlayer.ChannelName)'),
           rule(h, ch), run(260, h, '$VAR[FGO_ChapterLine]', f, c, ch)]
    on_air = LIVE + ' + !Player.IsTimeshifting'
    it.append(group(0, (h - 32) // 2, img(0, 0, 92, 32, 'ffe5484d') + icon(14, 12, 8, 'fg/circle.png', 'ffffffff') +
                    lab(30, 0, 56, 32, '[B][UPPERCASE]%s[/UPPERCASE][/B]' % addon(32477), 'pl_cap_16'), on_air, '', 92, 32))
    return it


def chip(h, text, v):
    """a square outline chip as wide as its text"""
    line = '<%s border="2" colordiffuse="73ffffff">fg/fgs_frame66.png</%s>'          # a line of 1 px
    return ('<control type="button"><left>0</left><top>%d</top><width min="46" max="320">auto</width><height>34</height><label>%s</label><font>pl_small_20_bold</font>'
            '<textcolor>ffffffff</textcolor><focusedcolor>ffffffff</focusedcolor><disabledcolor>ffffffff</disabledcolor><align>center</align><aligny>center</aligny><textoffsetx>12</textoffsetx>'
            '%s%s<enable>false</enable>%s</control>' % ((h - 34) // 2, text, line % (('texturefocus',) * 2), line % (('texturenofocus',) * 2), vis(v)))


def right(h, left):
    """what Skippy or the player says | the quality chips, the times; 8 px between the chips, wider steps are spacers"""
    sp = lambda w, v='': '<control type="group"><width>%d</width><height>%d</height>%s</control>' % (w, h, vis(v))
    slot = '$EXP[FGO_HasSlot]'
    ok = '$EXP[Aeon_Chip_player] + [!%s | !%s]' % (LIVE, slot)
    # its room is what the others really leave (0.59.5; it was 290 with an HDR chip and 425 without, the user: "there is also space
    # available to make the up next section wider"). From left to right: the title (480 at most; an unseen box tells whether it is
    # over 360), "S12 • E24" with its line (189), 32 free, the line before the chips (57), the chips (4K, DV P8.1 and TrueHD Atmos 7.1:
    # 360, without the HDR chip 288), 28, the times. Live TV has no chips then
    hdr = '!String.IsEmpty(VideoPlayer.HdrType)'
    say = lambda mx, v: fit(mx, h, '$VAR[FGO_Slot]', 'pl_ui_24', 'e0ffffff', '%s + %s' % (slot, v))
    fit(360, h, '$VAR[FG_OSDCardTitle]', 'pl_serif_30', v='!%s + %s' % (LIVE, slot))
    wide = 'Control.IsVisible(%d)' % (PROBE + len(PROBES) - 1)
    o = [say(480, LIVE)]
    for tc, tw in TIMES:
        for hc, chips in ((hdr, 360), ('String.IsEmpty(VideoPlayer.HdrType)', 288)):
            for wc, title in (('!' + wide, 360), (wide, 480)):
                o.append(say(END - left - title - 189 - 32 - 57 - chips - 28 - tw, '!%s + %s + %s + %s' % (LIVE, tc, hc, wc)))
    o += [sp(12, slot), rule(h, slot), sp(12, slot),
         chip(h, '$VAR[OSD_FlagResolution]', '!String.IsEmpty(VideoPlayer.VideoResolution) + ' + ok), chip(h, '$VAR[FG_ChipHDR]', '!String.IsEmpty(VideoPlayer.HdrType) + ' + ok),
         chip(h, '$VAR[OSD_FlagAudio]', '!String.IsEmpty(VideoPlayer.AudioCodec) + ' + ok), sp(12, ok)]
    return row(700, 0, END - 700, h, o + times(h), 'right', 8)


def header():
    o = [auto(420, 64, '[UPPERCASE]$LOCALIZE[31017][/UPPERCASE]', 'pl_ui_24_semibold', 'bfffffff'), rule(64, 'Player.HasVideo'),
         art(0, -2, 330, 68, '$VAR[FG_OSDLogo]', '$EXP[FG_NPLogo]', 'left'),
         fit(760, 64, '[B]$VAR[Aeon_OSD_Title][/B]', 'pl_ui_24', 'ffffffff', '!$EXP[FG_NPLogo]')]
    drop = ('<animation type="WindowOpen" tween="cubic" easing="out" delay="300" condition="!Skin.HasSetting(aeon.reducemotion)"><effect type="slide" start="0,-40" '
            'end="0,0" time="300"/><effect type="fade" start="0" end="100" time="300"/></animation>')
    return group(0, 0, row(96, 40, 1240, 64, o, gap=24), '', drop)


def vignette():
    """the left side darkens and carries the tag line, the plot and who made it (Skin settings > Seek bar / OSD: always,
    while paused, never); it makes room for the trickplay picture while you skip"""
    def who(name, value, v):
        return group(0, 0, lab(0, 0, 112, 32, name, 'pl_cap_21', '9effffff') + lab(124, 0, 636, 32, value, 'pl_cap_21'), v, '', 760, 32)

    def gap(n, v=''):
        return '<control type="group"><width>760</width><height>%d</height>%s</control>' % (n, vis(v))
    tagl, plot = '!String.IsEmpty(VideoPlayer.Tagline)', '!String.IsEmpty(VideoPlayer.Plot)'
    d = '!String.IsEmpty(VideoPlayer.Director)'
    c = '!String.IsEmpty(Window(Home).Property(aeon.osd.cast)) + String.IsEqual(Window(Home).Property(aeon.osd.cast.src),Player.FilenameAndPath)'
    box = lambda mx, text, font, col, v, s='': ('<control type="textbox"><width>760</width><height max="%d">auto</height><font>%s</font><textcolor>%s</textcolor>'
                                                '<label>%s</label>%s%s</control>' % (mx, font, col, text, s, vis(v)))
    items = [box(100, '$INFO[VideoPlayer.Tagline]', 'pl_title_40', 'ffffffff', tagl), gap(25, tagl + ' + ' + plot),
             # 0.59.3: from its first line on every opening. Kodi keeps the scroll place and the time of a text box while its window
             # is closed: FGO_Plot changes per opening (back to the top), a key press starts the 8 s anew, and hiding for a skip
             # hides the box itself a little sooner than the group around it (Kodi puts a hidden box back to the top)
             box(156, '$VAR[FGO_Plot]', 'pl_ui_26_tall', 'ebffffff', plot + ' + $EXP[FGO_Vig]', '<autoscroll delay="8000" time="3000" repeat="8000">Control.IsVisible(%d) + System.IdleTime(1)</autoscroll>' % LONG +
                 '<animation effect="fade" start="100" end="0" time="90">Hidden</animation>'),
             gap(25, '[%s] | [%s]' % (d, c)), img(0, 0, 760, 1, '40ffffff', v='[%s] | [%s]' % (d, c)), gap(21, '[%s] | [%s]' % (d, c)),
             who('$LOCALIZE[20339]', '$INFO[VideoPlayer.Director]', d), gap(4, '%s + %s' % (d, c)), who('$LOCALIZE[206]', '$INFO[Window(Home).Property(aeon.osd.cast)]', c)]
    text = ('<control type="grouplist"><left>38</left><top>117</top><width>760</width><height>472</height><orientation>vertical</orientation><align>bottom</align><itemgap>0</itemgap>%s</control>' % ''.join(items))
    # does the plot need more than its four lines? A box with height "auto" counts one line too few (Kodi: text height / line height,
    # and the last line has no line space), so it would scroll a plot that fits. An unseen box of the full height tells: its scroll
    # bar (also unseen, no pictures) is only "visible" when there is more than one page.
    probe = ('<control type="textbox"><left>38</left><top>200</top><width>760</width><height>156</height><font>pl_ui_26_tall</font><textcolor>00ffffff</textcolor>'
             '<label>$VAR[FGO_Plot]</label><pagecontrol>%d</pagecontrol></control>'
             '<control type="scrollbar" id="%d"><left>38</left><top>200</top><width>1</width><height>156</height><orientation>vertical</orientation><showonepage>false</showonepage>'
             '<texturesliderbackground /><texturesliderbar /><texturesliderbarfocus /><textureslidernib /><textureslidernibfocus /></control>' % (LONG, LONG))
    return group(0, 0, img(0, 0, 1528, 1080, 'ff000000', 'fg/fgs_vig.png') + probe + text, '$EXP[FGO_Vig]', FADE)


def tile(w, h, t):
    """the poster flush in the corner; Live TV: the channel"""
    s = h >= 200
    return (art(0, t, w, h, '$VAR[Aeon_OSD_Poster]', '!' + LIVE) +
            group(0, t, img(0, 0, w, h, '12ffffff') + art(*((18, 54, 120, 82) if s else (8, 16, 60, 42)), info='$INFO[VideoPlayer.Cover]', how='center') +
                  lab(0, 156 if s else 66, w, 44 if s else 32, '$INFO[VideoPlayer.ChannelNumberLabel]', 'pl_ui_24_semibold' if s else 'pl_small_20_semibold', align='center'), LIVE, '', w, h) +
            img(w, t, 1, h, HAIR))


def disc(w, t, d, out, rise):
    """the disc art comes out of the poster's top edge, "out" of its d pixels showing (the hole whole); the poster hides the rest.
    One turn in 6 s while the film plays, as everywhere in the skin; still while paused and with Reduce motion"""
    up = ('<animation type="WindowOpen" tween="cubic" easing="out" condition="!Skin.HasSetting(aeon.reducemotion)"><effect type="slide" start="0,%d" end="0,0" delay="300" time="500"/></animation>' % out) if rise else ''
    return group(0, 0, '<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><aspectratio>keep</aspectratio>'
                 '<texture background="true" diffuse="aeon/mask_circle.png">$VAR[Aeon_DiscArt]</texture>'
                 '<animation type="Conditional" reversible="false" condition="Player.Playing + !Player.Paused + !Skin.HasSetting(aeon.reducemotion)" loop="true">'
                 '<effect type="rotate" start="0" end="-360" center="auto" time="6000" tween="linear"/></animation></control>' % ((w - d) // 2, t - out, d, d),
                 '$EXP[FG_OSDHasDisc] + !' + LIVE, up)


def controls(poster):
    b = PW + 1 if poster else 0
    w = 1920 - b
    o = [shade(620, 460, '8c', True), shade(0, 220, 'c7'), vignette(), header(),
         group(0, 0, '<include>FG_ClockCapsuleEnds</include>', '!Skin.HasSetting(aeon.osd.noclock)')]
    if poster:
        o.append(disc(PW, T, 144, 90, True))
    o.append(img(0, T, 1920, 1080 - T, FROST))
    if poster:
        o.append(tile(PW, 1080 - T, T))
    o.append(timeline(b, T + 8, w, '[Control.HasFocus(87) | $EXP[OSD_SeekActive]]'))
    o.append(frame(b, T, w, 28, '$VAR[FG_SeekRing]', on(87)))
    o.append(row(b + 24, T + 28, 1160, 86, facts(86, False)))
    o.append(group(0, T + 28, right(86, b + 24)))
    o.append(img(b, 960, w, 1, HAIR))
    first = ''.join(cell(i, CW * (ROW1.index(i) if i in ROW1 else ROW1L.index(i)), i in (600, 610), CW if i in ROW1 and i in ROW1L else 0) for i in ROW1 + [x for x in ROW1L if x not in ROW1])
    second = ''.join(cell(i, CW * k, False) for k, i in ((0, 70046), (1, 70049), (2, 70048), (2, 70054), (3, 70044), (3, 70055), (4, 70043), (5, 70051), (5, 70052)))
    o.append('<control type="group" id="200">%s%s</control>' % (group(b, 961, first), group(TOOLX, 961, second)))
    m = b + 6 * CW
    o.append(img(m, 961, 1, H, SOFT) + group(m, 961, here(0, TOOLX - m)))
    o.append(probes(b + 24, T + 28))
    # the time line: Left / Right are Kodi's step seek, OK pauses / plays, Up asks the skip button or opens the information
    o.append('<control type="button" id="87"><description>time line</description><left>%d</left><top>%d</top><width>%d</width><height>28</height><label></label><texturefocus /><texturenofocus />'
             '<onleft>Action(StepBack)</onleft><onright>Action(StepForward)</onright><onclick>PlayerControl(Play)</onclick>'
             '<onup condition="$EXP[FG_SkipAsk]">SetFocus(88)</onup><onup condition="!$EXP[FG_SkipAsk]">Action(Info,fullscreenvideo)</onup>'
             '<ondown condition="%s">602</ondown><ondown condition="!%s">603</ondown><visible>Player.SeekEnabled</visible></control>' % (b, T, w, PAUSABLE, PAUSABLE))
    # Skippy's skip button stands on the bar's top edge, right-aligned with the times (the skip dialog itself is closed meanwhile)
    rise = ('<animation type="Visible" condition="!Skin.HasSetting(aeon.reducemotion)"><effect type="fade" start="0" end="100" time="200"/>'
            '<effect type="slide" start="0,16" end="0,0" time="240" tween="cubic" easing="out"/></animation>')
    o.append(group(0, 0, '<include content="FGO_Skip"><param name="lit" value="Control.HasFocus(88)"/></include>' +
                   '<control type="button" id="88"><left>0</left><top>0</top><width>424</width><height>64</height><label></label><texturefocus /><texturenofocus />'
                   '<onclick>RunScript(service.skippy,skip_current)</onclick><onup>noop</onup><ondown>87</ondown><onleft>noop</onleft><onright>noop</onright></control>',
                   '$EXP[FG_SkipAsk] + !$EXP[FGO_TrickOn]', rise).replace('<left>0</left><top>0</top>', '<left>%d</left><top>%d</top>' % (END - 424, T - 64), 1))
    return ''.join(o)


# ------------------------------------------------------------------ the small seek bar (skipping, paused)
def small(poster):
    b = PS + 1 if poster else 0
    w = 1920 - b
    x = PW + 1 if poster else 80                 # the state cell ends where the big poster does: the title keeps its place
    o = [shade(780, 300, 'b3', True)]
    if poster:
        o.append(disc(PS, TS, 70, 44, False))
    o.append(img(0, TS, 1920, 1080 - TS, FROST))
    if poster:
        o.append(tile(PS, 1080 - TS, TS))
    o.append(timeline(b, TS + 8, w, '$EXP[OSD_SeekActive]'))
    # where midnight / your bedtime falls: a tick through the line with the moon under it
    ticks = ''.join('<animation effect="slide" end="%.2f,0" time="0" condition="String.IsEqual(Window(Home).Property(aeon.bedpct),%d)">Conditional</animation>' % (w * n / 100.0, n) for n in range(1, 100))
    o.append(group(b - 2, TS, img(0, 0, 4, 28, 'ffffffff') + icon(-7, 31, 18, 'aeon/icons/moon.png', 'd9ffffff'),
                   '$EXP[AGOSD_ShowBedtime] + !String.IsEmpty(Window(Home).Property(aeon.bedpct)) + !' + LIVE, ticks))
    sw = x - 1 - b                               # the state: what the player is doing
    # Kodi buffers for a moment after every skip: the percentage only when it lasts, or "0%" would flash each time
    seek, busy = '$EXP[FGO_Skipping]', '[Player.Caching + !Player.HasPerformedSeek(2)]'
    calm = '!%s + !%s' % (busy, seek)
    st = [icon((sw - 34) // 2, 7, 34, '$VAR[FGO_StateIcon]', 'ffffffff', '[Player.Paused + !%s] | %s' % (busy, seek)),
          icon((sw - 34) // 2, 26, 34, 'aeon/icons/play.png', 'ffffffff', '!Player.Paused + ' + calm),          # just playing: no word
          lab(0, 21, sw, 44, '$INFO[Player.CacheLevel,,%]', 'pl_ui_24_bold', align='center', v=busy + ' + !' + seek),
          lab(2, 43, sw - 4, 28, '$VAR[FGO_StateText]', 'pl_small_20_bold', align='center', v=seek, scroll=True),
          lab(2, 43, sw - 4, 28, '[UPPERCASE][B]$VAR[FGO_StateText][/B][/UPPERCASE]', 'pl_cap_16', align='center', v='Player.Paused + ' + calm, scroll=True)]
    o.append(group(b, TS + 28, ''.join(st)) + img(x - 1, TS + 28, 1, 86, SOFT))
    o.append(row(x + 24, TS + 28, 1160, 86, facts(86, True)))
    ends = '!String.IsEmpty(Player.FinishTime) + !' + LIVE
    o.append(row(1000, TS + 28, END - 1000, 86, [auto(560, 86, '$VAR[FGO_EndLine]', 'pl_ui_22', 'bdffffff', ends, True), rule(86, ends, 28)] + times(86), 'right'))
    return ''.join(o)


# ------------------------------------------------------------------ the trickplay picture
def trick(poster):
    """a square box standing on the bar's top edge, centred on the marker, the time under the picture; 158 high for
    wide films, 198 for 16:9. It stops at the poster's right edge, so it never covers the disc. Positions: 101 slides on Trickplay.PreviewSlot, as service.trickplay wants them."""
    F = '$VAR[FGO_Frost]'

    def box(ph, v):
        t = 199 - ph
        return group(0, 0, img(0, t - 1, 352, ph + 42, F) + art(1, t, 350, ph, '$INFO[Window.Property(Trickplay.PreviewImage)]') +
                     img(0, t - 1, 352, 1, '73ffffff') + img(0, t, 1, ph + 41, '73ffffff') + img(351, t, 1, ph + 41, '73ffffff'), v)
    inner = (box(158, '$EXP[FGO_Wide]') + box(198, '!$EXP[FGO_Wide]') + lab(0, 199, 352, 41, '$VAR[OSD_SeekTimeLabel]', 'pl_ui_24_bold', align='center'))
    seen = ('String.IsEqual(Window.Property(Trickplay.PreviewVisible),true) + !String.IsEmpty(Window.Property(Trickplay.PreviewImage)) + '
            'String.IsEmpty(Window(Home).Property(Skippy.Skipping)) + !Window.IsVisible(fullscreeninfo)')
    fade = '<animation effect="fade" start="0" end="100" time="150">Visible</animation><animation effect="fade" start="100" end="0" time="100">Hidden</animation>'

    def at(gid, b, top, v, extra=''):
        least = max(0, b - 1)
        w = 1920 - b
        slides = ''.join('<animation effect="slide" end="%d,0" time="0" condition="String.IsEqual(Window.Property(Trickplay.PreviewSlot),%d)">Conditional</animation>'
                         % (min(1568, max(least, round(b + w * s / 100.0 - 176))), s) for s in range(101))
        return ('<control type="group" id="%d"><visible>%s</visible><left>0</left><top>%d</top><width>352</width><height>240</height><zorder>10</zorder>'
                '<colordiffuse>$INFO[Window.Property(Trickplay.PreviewColorDiffuse)]</colordiffuse>%s%s%s%s</control>' % (gid, both(seen, v), top - 240, slides, extra, fade, inner))
    if poster:
        return at(94103, PW + 1, T, 'Window.IsVisible(videoosd)') + at(94104, PS + 1, TS, '!Window.IsVisible(videoosd)')
    return at(94103, 0, TS, '', '<animation effect="slide" end="0,%d" time="0" condition="Window.IsVisible(videoosd)">Conditional</animation>' % (T - TS))


# ------------------------------------------------------------------ variables, the skip button
def variables():
    def var(name, *vals):
        return '\t<variable name="%s">\n%s\t</variable>\n' % (name, ''.join('\t\t<value%s>%s</value>\n' % (' condition="%s"' % c if c else '', v) for c, v in vals))

    def exp(name, v):
        return '\t<expression name="%s">%s</expression>\n' % (name, v)
    seg = 'Window(Home).Property(Skippy.Segment.%s)'
    return ''.join([
        '\t<!-- the bar: the style\'s material (Dark / Clear / Frost), a little denser than a card because text runs over it -->\n',
        var('FGO_Frost', ('$EXP[FGX_On]', '$VAR[FG_FrostX]'), ('String.IsEqual(Skin.String(aeon.fgmat),frost) | String.IsEqual(Skin.String(aeon.fgmat),raised)', 'b82a2e38'),
            ('String.IsEqual(Skin.String(aeon.fgmat),clear)', '8014161c'), ('', 'cc0f1116')),
        '\t<!-- plot and people beside the controls: always (default since 0.59.3) / while paused / never; not while you skip -->\n',
        var('FGO_Plot', ('!String.IsEmpty(Window(Home).Property(aeon.osd.flip))', '$INFO[VideoPlayer.Plot][B][/B]'), ('', '$INFO[VideoPlayer.Plot]')),
        exp('FGO_Vig', '!String.IsEqual(Skin.String(aeon.osd.vig),never) + [!String.IsEqual(Skin.String(aeon.osd.vig),paused) | Player.Paused] + !$EXP[OSD_SeekActive] + !$EXP[FG_OSDLive] + '
            '!$EXP[Aeon_OSD_Trailer] + [!String.IsEmpty(VideoPlayer.Plot) | !String.IsEmpty(VideoPlayer.Tagline)]'),
        # ... and so far to the right that its picture reaches the skip button (from x 1472)
        exp('FGO_TrickOn', '[String.IsEqual(Window(seekbar).Property(Trickplay.PreviewVisible),true) + Integer.IsGreater(Window(seekbar).Property(Trickplay.PreviewSlot),64)]'),
        exp('FGO_Wide', 'String.StartsWith(VideoPlayer.VideoAspect,2.)'),
        exp('FGO_Skipping', '[!String.IsEmpty(Player.SeekNumeric) | !String.IsEmpty(Player.SeekStepSize) | [Player.HasPerformedSeek(3) + !String.IsEmpty(Player.SeekOffset)] | Player.Forwarding | Player.Rewinding]'),
        # not for a skip: it buffers a moment every time and the genre would blink
        exp('FGO_Busy', '[[Player.Caching + !Player.HasPerformedSeek(3)] | Player.Forwarding | Player.Rewinding]'),
        exp('FGO_HasSlot', '[$EXP[FGO_Busy] | [$EXP[FG_OSDLive] + !String.IsEmpty(VideoPlayer.NextTitle)] | [!$EXP[FG_OSDLive] + [$EXP[FG_SkippyNow] | $EXP[FG_OSDUpNext] | $EXP[FG_SkippyNext]]]]'),
        '\t<!-- before the times: what the player is doing, else the segment playing, else what is up next, else Skippy\'s next segment -->\n',
        var('FGO_Slot', ('$EXP[FGO_Busy]', '[B][UPPERCASE]$VAR[Aeon_OSD_State][/UPPERCASE][/B]'),
            ('$EXP[FG_OSDLive]', '[COLOR 99ffffff]$LOCALIZE[31126]$INFO[VideoPlayer.NextStartTime, ,][/COLOR]   $INFO[VideoPlayer.NextTitle]'),
            ('$EXP[FG_SkippyNow]', '$INFO[%s][COLOR 99ffffff]$INFO[%s,  ·  , $LOCALIZE[31965]][/COLOR]' % (seg % 'Type', seg % 'Remaining')),
            ('$EXP[FG_OSDUpNext]', '[COLOR 99ffffff]$LOCALIZE[31235][/COLOR]   $INFO[Window(Home).Property(Skippy.NextEpisode.Label)]'),
            ('$EXP[FG_SkippyNext]', '[COLOR 99ffffff]$LOCALIZE[31126][/COLOR]   $INFO[%s]$INFO[%s, $LOCALIZE[31966] ,]' % (seg % 'Next.Type', seg % 'Next.Start'))),
        '\t<!-- the middle of the button row: the name of the button in focus, and what is on now -->\n',
        var('FGO_Here', *([(on(i), TRANS[i][1]) for i in TRANS] + [(on(i), TOOLS[i][1]) for i in TOOLS] + [(on(87), addon(S_SKIPS))])),
        var('FGO_HereOn', *[(on(i), TOOLS[i][2]) for i in TOOLS if TOOLS[i][2]]),
        var('FGO_Time', ('', '$VAR[OSD_SeekTimeLabel] [COLOR 99ffffff]/ $VAR[Aeon_OSD_Total][/COLOR]')),
        var('FGO_EndLine', ('!String.IsEmpty(Player.FinishTime)', '$LOCALIZE[31030] $INFO[Player.FinishTime]$VAR[AG_BedLine]')),
        var('FGO_Subs', ('!VideoPlayer.HasSubtitles', '$LOCALIZE[231]'), ('!VideoPlayer.SubtitlesEnabled', '$LOCALIZE[31548]'),
            ('!String.IsEmpty(Window(Home).Property(aeon.osd.subs))', '$INFO[Window(Home).Property(aeon.osd.subs)]'),
            ('!String.IsEmpty(VideoPlayer.SubtitlesLanguage)', '$INFO[VideoPlayer.SubtitlesLanguage]'), ('', '$LOCALIZE[31547]')),
        var('FGO_Audio', ('!String.IsEmpty(VideoPlayer.AudioCodec)', '$VAR[OSD_FlagAudio]'), ('!String.IsEmpty(VideoPlayer.AudioLanguage)', '$INFO[VideoPlayer.AudioLanguage]'), ('', '$LOCALIZE[231]')),
        '\t<!-- Kodi writes a chapter below 10 as 05 -->\n',
        var('FGO_Ch', *([('Integer.IsEqual(Player.Chapter,%d)' % n, str(n)) for n in range(1, 10)] + [('', '$INFO[Player.Chapter]')])),
        var('FGO_ChAll', *([('Integer.IsEqual(Player.ChapterCount,%d)' % n, str(n)) for n in range(1, 10)] + [('', '$INFO[Player.ChapterCount]')])),
        exp('FGO_HasChapter', '[[%s | [!Integer.IsGreater(Player.ChapterCount,1) + $EXP[OSD_HasSkChapters]]] + !%s]' % (CHAP, LIVE)),
        var('FGO_ChapterLine', (CHAP, '$LOCALIZE[21396] $VAR[FGO_Ch] / $VAR[FGO_ChAll]'), ('', '$VAR[FG_OSDChapter]')),
        '\t<!-- chapters from a side file (aeon.sk.*) are on the line, but Kodi\'s chapter window cannot list them: shown, dimmed -->\n',
        var('FGO_Chapter', (CHAP, '$VAR[FGO_Ch] %s $VAR[FGO_ChAll]' % addon(32285)),
            ('$EXP[OSD_HasSkChapters]', '$INFO[Window(Home).Property(aeon.sk.part)] %s $INFO[Window(Home).Property(aeon.sk.count)]' % addon(32285)), ('', '$LOCALIZE[231]')),
        var('FGO_StateIcon', ('Player.Rewinding | String.StartsWith(Player.SeekStepSize,-) | [String.IsEmpty(Player.SeekStepSize) + Player.HasPerformedSeek(3) + String.StartsWith(Player.SeekOffset,-)]', 'aeon/icons/rewind.png'),
            ('$EXP[FGO_Skipping]', 'aeon/icons/forward.png'), ('Player.Paused', 'aeon/icons/pause.png'), ('', 'aeon/icons/play.png')),
        var('FGO_StateText', ('!String.IsEmpty(Player.SeekNumeric)', '$INFO[Player.SeekNumeric]'), ('!String.IsEmpty(Player.SeekStepSize)', '$INFO[Player.SeekStepSize]'),
            ('Player.Forwarding | Player.Rewinding', '$VAR[OSD_Speed]'), ('Player.HasPerformedSeek(3) + !String.IsEmpty(Player.SeekOffset)', '$INFO[Player.SeekOffset]'),
            # the cell is 79 wide: "Paused" fits in English, elsewhere the button's shorter word
            ('Player.Paused + String.StartsWith(System.Language,English)', '$LOCALIZE[31356]'), ('Player.Paused', '$LOCALIZE[31048]')),
    ])


def skip():
    """Skippy's skip button as a square piece (Skin settings: Tab = white, 356 wide; Glass = the bar's frost, 424 wide),
    right-aligned in 424 x 64. With the focus: the white one in the accent frame, the frosted one the frosted bar."""
    ring = lambda dark: (icon(8, 8, 48, 'fg/circle.png', 'fg_ink' if dark else '1fffffff') + icon(8, 8, 48, 'fg/pring/track.png', '40ffffff') +
                         icon(8, 8, 48, '$VAR[Aeon_SkipRingTex]', 'ffffffff') + icon(22, 22, 20, 'aeon/icons/next.png', 'ffffffff'))
    name = '$LOCALIZE[31964] $INFO[Window(Home).Property(Skippy.Segment.Type)]'
    left = '$INFO[Window(Home).Property(Skippy.Segment.Remaining)]'
    white = (img(0, 0, 356, 64, 'ffffffff') + frame(0, 0, 356, 64, '$VAR[FG_SeekRing]', '$PARAM[lit]', 4) + ring(True) +
             lab(70, 0, 202, 64, name, 'pl_ui_22_bold', 'fg_ink') + lab(272, 0, 68, 64, left, 'pl_small_20_semibold', '990f1115', 'right'))
    frost = (img(0, 0, 424, 64, FROST) + '<control type="image"><width>424</width><height>64</height><texture border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texture><visible>$PARAM[lit]</visible></control>' +
             group(6, 0, ring(False)) + lab(76, 0, 264, 64, name, 'pl_ui_22_bold') + lab(340, 0, 68, 64, left, 'pl_small_20_semibold', 'c7ffffff', 'right'))
    return ('\t<include name="FGO_Skip">\n\t\t<param name="lit">false</param>\n\t\t<definition>\n\t\t\t%s\n\t\t\t%s\n\t\t</definition>\n\t</include>\n'
            % (group(68, 0, white, '!$EXP[FG_SkipGlass]'), group(0, 0, frost, '$EXP[FG_SkipGlass]')))


def pretty(x, ind=2):
    """one control per line, indented (leaf controls stay on one line)"""
    out, depth = [], ind
    for part in re.split(r'(?=<control\b)|(?<=</control>)', x):
        if not part:
            continue
        opens, closes = part.count('<control'), part.count('</control>')
        if closes and not opens:
            depth -= closes
        out.append('\t' * depth + part)
        if opens and not closes:
            depth += 1
    return '\n'.join(out) + '\n'


def include_file():
    def inc(name, body):
        return '\t<include name="%s">\n%s\t</include>\n' % (name, pretty(body))

    def pick(name):
        return ('\t<include name="%s">\n\t\t<include condition="!%s">%s_P</include>\n\t\t<include condition="%s">%s_N</include>\n\t</include>\n' % (name, NOPOST, name, NOPOST, name))
    wr(os.path.join(D, OUT), '<?xml version="1.0" encoding="UTF-8"?>\n<!-- written by _src/fgsosd_0591.py: do not edit here.\n'
       '     The player controls of the Fusion style: a full-width bar on the bottom edge with the time line on its top edge\n'
       '     (FGS_OSD), the small bar while skipping or paused (FGS_SeekSmall) and the trickplay picture (FGS_Trick).\n'
       '     _P with the poster in the corner, _N without (Skin settings > Show poster on OSD controls). -->\n<includes>\n' +
       variables() + skip() + pick('FGS_OSD') + pick('FGS_SeekSmall') + pick('FGS_Trick') +
       inc('FGS_OSD_P', controls(True)) + inc('FGS_OSD_N', controls(False)) + inc('FGS_SeekSmall_P', small(True)) + inc('FGS_SeekSmall_N', small(False)) +
       inc('FGS_Trick_P', trick(True)) + inc('FGS_Trick_N', trick(False)) + '</includes>\n')


# ------------------------------------------------------------------ pictures, fonts
def pictures():
    m = os.path.join(SKIN, 'media', 'fg')
    Image.new('RGBA', (4, 12), (255,) * 4).save(os.path.join(m, 'fgs_gap4.png'))
    Image.new('RGBA', (6, 28), (255,) * 4).save(os.path.join(m, 'fgs_mark28.png'))
    Image.new('RGBA', (4, 28), (255, 255, 255, 0)).save(os.path.join(m, 'fgs_mark28_bg.png'))
    f = Image.new('RGBA', (4, 256))
    for y in range(256):
        for x in range(4):
            f.putpixel((x, y), (255, 255, 255, 255 - y))
    f.save(os.path.join(m, 'fgs_fade.png'))
    stops = ((0, .88), (.38, .80), (.70, .42), (1, 0))
    v = Image.new('RGBA', (700, 4))
    for x in range(700):
        p = x / 699.0
        a = next(a0 + (a1 - a0) * (p - p0) / (p1 - p0) for (p0, a0), (p1, a1) in zip(stops, stops[1:]) if p <= p1)
        for y in range(4):
            v.putpixel((x, y), (255, 255, 255, round(a * 255)))
    v.save(os.path.join(m, 'fgs_vig.png'))


def fonts():
    import fonts as hf
    p = os.path.join(D, 'Font.xml')
    t = rd(p)
    base = hf.strip(t)
    base = re.sub(r'[ \t]*<font><name>ui_32</name>.*?</font>\n', '', base)             # 0.59.1's design F
    for new, size, like, tall in (('ui_30', 30, 'ui_28', ''), ('title_40', 40, 'title_50', ''), ('ui_26_tall', 26, 'ui_26', '<linespacing>1.23</linespacing>')):
        base = re.sub(r'[ \t]*<font><name>%s</name>.*?</font>\n' % new, '', base)
        base, n = re.subn(r'([ \t]*)<font><name>%s</name>(.*?)<size>\d+</size>(.*?)</font>\n' % like,
                          lambda m: m.group(0) + '%s<font><name>%s</name>%s<size>%d</size>%s</font>\n' % (m.group(1), new, m.group(2), size, tall + m.group(3)), base)
        assert n == 7, (new, n)
    wr(p, hf.build(base, hf.read_marker(t) or {}))


# ------------------------------------------------------------------ the windows
def once(t, old, new, n=1):
    if new in t:
        return t
    assert t.count(old) == n, (t.count(old), old[:120])
    return t.replace(old, new)


DA = 'Skin.String(aeon.osd.discart)'


def disc_on():
    """Skin settings > Spinning disc art: nothing chosen yet = on in Fusion (the user, 2026-12-29), off in the other styles"""
    p = os.path.join(D, 'Includes_FusedPlayer.xml')
    t = rd(p)
    new = ('<expression name="Aeon_OSDDisc">[String.IsEqual(%s,both) | [String.IsEmpty(%s) + $EXP[FGS]] | [String.IsEqual(%s,video) + Player.HasVideo] | [String.IsEqual(%s,music) + Player.HasAudio]]</expression>' % ((DA,) * 4))
    t, n = re.subn(r'<expression name="Aeon_OSDDisc">.*?</expression>', lambda m: new, t)
    assert n == 1, n
    wr(p, t)


def disc_row(t):
    """row 9725: with nothing chosen Fusion lights Both; Off is kept as a word there, else it would be the default again"""
    s, e = sr.item_span(t, 9725)
    x = t[s:e]
    if '$EXP[FGS]] | String.IsEqual(%s,off)' % DA in x:
        return t
    for old, new in (('[String.IsEmpty(%s) | String.IsEqual(%s,off)]' % (DA, DA), '[[String.IsEmpty(%s) + !$EXP[FGS]] | String.IsEqual(%s,off)]' % (DA, DA)),
                     ('[String.IsEqual(%s,both)]' % DA, '[String.IsEqual(%s,both) | [String.IsEmpty(%s) + $EXP[FGS]]]' % (DA, DA))):
        assert old in x, old
        x = x.replace(old, new)
    m = re.search(r'([ \t]*)<onclick condition="([^"]*)">Skin\.Reset\(aeon\.osd\.discart\)</onclick>', x)
    x = x.replace(m.group(0), '%s<onclick condition="%s + !$EXP[FGS]">Skin.Reset(aeon.osd.discart)</onclick>\n%s<onclick condition="%s + $EXP[FGS]">Skin.SetString(aeon.osd.discart,off)</onclick>'
                  % (m.group(1), m.group(2), m.group(1), m.group(2)))
    return t[:s] + x + t[e:]


def hooks():
    disc_on()
    p = os.path.join(D, 'VideoOSD.xml')
    # 0.59.3: turns over on every opening, for the plot (FGO_Plot); Kodi looks at both conditions before it runs either
    f = 'Window(Home).Property(aeon.osd.flip)'
    wr(p, once(rd(p), '\t<defaultcontrol always="true">602</defaultcontrol>\n',
               '\t<onload condition="String.IsEmpty(%s)">SetProperty(aeon.osd.flip,1,home)</onload>%s\n\t<onload condition="!String.IsEmpty(%s)">ClearProperty(aeon.osd.flip,home)</onload>\n'
               '\t<defaultcontrol always="true">602</defaultcontrol>\n' % (f, MARK, f)))
    p = os.path.join(D, 'Includes.xml')
    wr(p, once(rd(p), '\t<include file="Includes_FusedPlayer.xml"/>\n', '\t<include file="Includes_FusedPlayer.xml"/>\n\t<include file="%s"/>\n' % OUT))
    p = os.path.join(D, 'Includes_Aeon_OSD.xml')
    wr(p, once(rd(p), '<include condition="Skin.HasSetting(aeon.fglass)">FG_OSD2</include>',
               '<include condition="$EXP[FGS]">FGS_OSD</include>%s<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_OSD2</include>' % MARK))
    p = os.path.join(D, 'DialogSeekBar.xml')
    t = rd(p)
    if MARK not in t:
        g = '\t\t\t<control type="group">\n\t\t\t\t<visible>$EXP[Aeon_VGlass]</visible>\n'
        assert t.count(g) == 2, t.count(g)
        i = t.index(g)
        t = t[:i] + '\t\t\t<include condition="$EXP[FGS]">FGS_SeekSmall</include>%s\n' % MARK + t[i:]
        t = t.replace(g, g.replace('$EXP[Aeon_VGlass]', '$EXP[Aeon_VGlass] + !$EXP[FGS]'))
        for a in ('Window.IsVisible(videoosd) + $EXP[Aeon_FGlass] + !Window.IsVisible(fullscreeninfo)</visible>', '!Window.IsVisible(videoosd) + $EXP[Aeon_VGlass] + !Window.IsVisible(fullscreeninfo)</visible>'):
            assert t.count(' + ' + a) == 1, a
            t = t.replace(' + ' + a, ' + !$EXP[FGS] + ' + a)
        j = t.rindex('\t\t</control>\n\t</controls>')
        t = t[:j] + '\t\t<include condition="$EXP[FGS]">FGS_Trick</include>\n' + t[j:]
    wr(p, t)
    p = os.path.join(D, 'Custom_1167_SkippySkip.xml')
    t = rd(p)
    # Fusion draws the skip button as one square piece, with and without the small bar (0.59.2, user: "only make it square for
    # Fusion, the round capsule is for Fused Glass style still"). It keeps its place when the bar comes up under it.
    t = re.sub(r'\t\t\t' + re.escape(MARK) + r'<control type="group">\n.*?\n\t\t\t</control>\n', '', t, flags=re.S)
    for c in ('!Window.IsVisible(seekbar)', 'Window.IsVisible(seekbar)'):          # the round capsule; the pill over the bar
        a, b = ('\t\t\t\t<visible>$EXP[Aeon_FGlass] + %s%s</visible>\n' % (x, c) for x in ('', '!$EXP[FGS] + '))
        t = t.replace(a, b)
        assert t.count(b) == 1, c
    g = '\t\t\t<control type="group">\n\t\t\t\t<visible>$EXP[Aeon_FGlass] + !$EXP[FGS] + Window.IsVisible(seekbar)</visible>\n'
    assert t.count(g) == 1
    edge = frame(0, 0, 424, 64, '73ffffff', '', 1)                                 # like the trickplay box, only while it stands alone
    # the dialog sits at 1400,834; Fusion's small bar starts at 966, the times end at END
    t = t.replace(g, '\t\t\t%s<control type="group">\n\t\t\t\t<left>%d</left><top>%d</top>\n\t\t\t\t<visible>$EXP[FGS] + ![Window.IsVisible(seekbar) + $EXP[FGO_TrickOn]]</visible>\n'
                     '\t\t\t\t<include content="FGO_Skip"><param name="lit" value="Control.HasFocus(10)"/></include>\n'
                     '\t\t\t\t%s\n\t\t\t</control>\n' % (MARK, END - 424 - 1400, TS - 64 - 834, group(0, 0, edge, '$EXP[FG_SkipGlass] + !Window.IsVisible(seekbar)')) + g)
    wr(p, t)


# ------------------------------------------------------------------ Skin settings > Seek bar / OSD: Plot with the player controls
def settings():
    p = os.path.join(D, 'SkinSettings.xml')
    t = rd(p)
    try:
        s, e = sr.item_span(t, ROW)
        t = t[:s].rstrip(' \t').rstrip('\n') + t[e:]
    except ValueError:
        pass
    x = sr.clone(t, TEMPLATE, ROW).replace('<!-- row %d -->' % ROW, '<!-- row %d (fgsosd_0591) -->' % ROW)
    for old, new in (('$LOCALIZE[31874]', addon(S_ROW)), ('aeon/icons/pause.png', 'aeon/icons/lines.png'), ('name="namew" value="498"', 'name="namew" value="438"'),
                     ('name="namefgs" value="599"', 'name="namefgs" value="539"')):
        assert old in x, old
        x = x.replace(old, new)
    for (ol, ow), (nl, nw) in (((560, 300), (500, 360)), ((560, 121), (500, 120)), ((681, 60), (620, 120)), ((741, 119), (740, 120))):
        a, b = '<left>%d</left><top>13</top><width>%d</width>' % (ol, ow), '<left>%d</left><top>13</top><width>%d</width>' % (nl, nw)
        assert a in x, a
        x = x.replace(a, b)
    ring = re.search(r'<left>(\d+)</left><top>9</top><width>(\d+)</width><height>52</height>', x)
    assert (ring.group(1), ring.group(2)) == ('556', '308'), ring.groups()
    x = x.replace(ring.group(0), '<left>496</left><top>9</top><width>368</width><height>52</height>')
    # first choice Always = the default (empty, and an old "always"), the middle one While paused (was: 5), Never stays
    x = x.replace('String.IsEmpty(Skin.String(aeon.pausebar))', '@A@').replace('String.IsEqual(Skin.String(aeon.pausebar),5)', '@P@')
    x = x.replace('Skin.Reset(aeon.pausebar)', '@SA@').replace('Skin.SetString(aeon.pausebar,5)', '@SP@').replace('aeon.pausebar', 'aeon.osd.vig')
    for k, v in (('@A@', '![String.IsEqual(Skin.String(aeon.osd.vig),paused) | String.IsEqual(Skin.String(aeon.osd.vig),never)]'), ('@P@', 'String.IsEqual(Skin.String(aeon.osd.vig),paused)'),
                 ('@SA@', 'Skin.Reset(aeon.osd.vig)'), ('@SP@', 'Skin.SetString(aeon.osd.vig,paused)')):
        assert k in x, k
        x = x.replace(k, v)
    x = x.replace('<label>5 s</label>', '<label>$LOCALIZE[112]</label>')
    t = sr.insert_after(t, AFTER, x)
    t = sr.set_item_visible(t, ROW, '$EXP[FGS]')
    wr(p, sr.renav(disc_row(t), LIST))
    q = os.path.join(D, 'Includes_Settings.xml')
    h = sr.add_help(rd(q), ROW, S_HELP)
    # the disc art row: where the disc is in this design
    h = re.sub(r'\t\t<value condition="Control\.HasFocus\(9725\) \+ \$EXP\[FGS\]">.*?</value>\n', '', h)
    i = h.index('\n', h.index('<variable name="Dlg_SkinHelp">')) + 1
    h = h[:i] + '\t\t<value condition="Control.HasFocus(9725) + $EXP[FGS]">%s</value>\n' % addon(S_DISC) + h[i:]
    wr(q, h)


def main():
    pictures()
    fonts()
    include_file()
    hooks()
    settings()
    import xml.dom.minidom
    for f in (OUT, 'VideoOSD.xml', 'Includes.xml', 'Includes_Aeon_OSD.xml', 'Includes_FusedPlayer.xml', 'DialogSeekBar.xml', 'Custom_1167_SkippySkip.xml', 'SkinSettings.xml', 'Includes_Settings.xml', 'Font.xml'):
        xml.dom.minidom.parse(os.path.join(D, f))
    t = rd(os.path.join(D, OUT))
    print('fgsosd:', len(t) // 1024, 'KB,', t.count('<control '), 'controls')


if __name__ == '__main__':
    main()
