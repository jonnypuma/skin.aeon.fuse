# -*- coding: utf-8 -*-
"""0.59.1 The player controls of the Fusion style: design F "Edge bar large" with its small seek bar and the trickplay
picture (user, 2026-12-28: "Build F"; mockup skin.glass/mockups/fusion-player, boards F, FSeek, FSmall, FSmallPause).

Written: 1080i/Includes_FusionPlayer.xml (FGS_OSD, FGS_SeekSmall, FGS_Trick, FGO_* variables) and three small images.
Changed: Includes.xml (the file), Includes_Aeon_OSD.xml (Aeon_OSD picks FGS_OSD in Fusion), DialogSeekBar.xml (Fusion
gets its own small bar and picture), Custom_1167_SkippySkip.xml (the skip button stands on the small bar),
Font.xml (ui_32, ui_26_tall and title_40 in every font set), the settings row 9897 on the Seek bar / OSD page.
The ids, actions and conditions of the buttons are those of FG_OSDRow (_src/fg_osdrow.py): 600-612, 70043-70055, 87
the time line, 88 the skip button, 200 the buttons' group. Every place in the 6 x 2 grid stays; a button that does not
apply is dimmed and disabled, and Kodi steps over it (it follows the disabled button's own Left / Right).
Run after fg_osdrow.py; then press_0582.py, changedmarks_0573.py, skin_previews.py, ok_only.py and clipfix_05812.py.
Repeatable."""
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
T, TS = 720, 936                                # top edge of the bar: the controls, the small seek bar
DIM = '4dffffff'                                # a button that does not apply
HAIR, SOFT, RULE = '26ffffff', '17ffffff', '52ffffff'
FROST = '$VAR[FGO_Frost]'
NOPOST = 'Skin.HasSetting(aeon.osd.noposter)'
LIVE = '$EXP[FG_OSDLive]'
SEEKABLE, PREVNEXT = 'Player.SeekEnabled', '$EXP[OSD_HasPrevNext]'
PAUSABLE = '[!$EXP[FG_OSDLive] | Player.PauseEnabled | Player.Paused | PVR.IsTimeShift]'
S_CAST, S_FIG, S_ROW, S_HELP, S_DISC = 32937, 32938, 32939, 32940, 32941
ROW, AFTER, TEMPLATE, LIST = 9897, 9537, 9537, 9784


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
    70043: ('aeon/icons/info.png', '$LOCALIZE[31573]', '$VAR[FGO_Info]', ['Action(Info,fullscreenvideo)'], '', 38),
    70051: ('common/aeon_ic_stats.png', addon(32757), addon(S_FIG), ['Action(PlayerProcessInfo)'], '', 38),
    70052: ('aeon/icons/ppi.png', addon(32757), addon(S_FIG), ['CancelAlarm(osd_timeout,true)', 'RunScript(script.tinyppi,dialog)'], '', 54),
    70054: ('aeon/icons/lines.png', '$LOCALIZE[19019]', '$INFO[VideoPlayer.ChannelName]', ['ActivateWindow(pvrosdchannels)'], '', 38),
    70055: ('aeon/icons/layers.png', '$LOCALIZE[19146]', '$INFO[VideoPlayer.ChannelGroup]', ['SetProperty(aeon.osdch.groups,1,home)', 'ActivateWindow(pvrosdchannels)'], '', 38),
}
ROW1, ROW1L = [600, 601, 602, 603, 606, 607], [610, 602, 603, 611, 612, 70053]
ROW2, ROW2L = [70046, 70049, 70048, 70044, 70043, 7005], [70046, 70049, 70054, 70055, 70043, 7005]       # 7005: 70052 with tinyPPI, else 70051
# from the second row up: the button above, or the nearest one that applies
UP = [[(600, PREVNEXT), (601, SEEKABLE), (602, '')], [(601, SEEKABLE), (602, '')], [(602, '')], [(603, '')], [(606, SEEKABLE), (603, '')],
      [(607, PREVNEXT), (606, SEEKABLE), (603, '')]]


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
                o += tag(name, cells[(k + step) % 6], '' if alone else c)
    return o


def nav1(i):
    o = sides(i, ROW1, ROW1L) + '<onup condition="Player.SeekEnabled">87</onup><onup condition="!Player.SeekEnabled">noop</onup>'
    for cells, tools, c in ((ROW1, ROW2, '!' + LIVE), (ROW1L, ROW2L, LIVE)):
        if i in cells:
            down = tools[cells.index(i)]
            if down == 70044:                    # no chapters: Information, the nearest that applies
                o += tag('ondown', 70044, both(c, CHAP)) + tag('ondown', 70043, both(c, '!' + CHAP))
            else:
                o += tag('ondown', down, c)
    return o


def nav2(i):
    key = 7005 if i in (70051, 70052) else i
    o = sides(key, ROW2, ROW2L)
    if key in ROW2:
        done = []
        for to, need in UP[ROW2.index(key)]:
            o += tag('onup', to, ' + '.join(['!' + LIVE] + ['!' + d for d in done] + ([need] if need else [])))
            done.append(need)
    if key in ROW2L:
        up = ROW1L[ROW2L.index(key)]
        if up == 602:
            o += tag('onup', 602, both(LIVE, PAUSABLE)) + tag('onup', 603, both(LIVE, '!' + PAUSABLE))
        else:
            o += tag('onup', up, LIVE)
    return o + '<ondown condition="%s">ActivateWindow(videobookmarks)</ondown><ondown condition="!%s">noop</ondown>' % (CHAP, CHAP)


def button(i, w, h, acts, need, nav):
    return ('<control type="button" id="%d"><left>0</left><top>0</top><width>%d</width><height>%d</height><label></label>'
            '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus><texturenofocus />'
            '%s%s%s</control>' % (i, w, h, ''.join('<onclick>%s</onclick>' % a for a in acts), nav, '<enable>%s</enable>' % need if need else ''))


def cell1(i, x, w, shift):
    tex, name, acts, need = TRANS[i]
    only = '' if i in ROW1 and i in ROW1L else (LIVE if i in ROW1L else '!' + LIVE)
    f = on(i)
    o = [img(0, 0, 1, 115, SOFT) if x else '', button(i, w, 115, acts, need, nav1(i))]
    if tex == 'rec':
        o += [icon((w - 28) // 2, 43, 28, 'fg/circle.png', 'ffe5484d', '!' + f), icon((w - 28) // 2 + 2, 29, 28, 'fg/circle.png', 'ffe5484d', f)]
    else:
        l = (w - 40) // 2
        o += [icon(l, 37, 40, tex, 'd1ffffff', both(need, '!' + f)), icon(l, 37, 40, tex, DIM, '!' + need) if need else '', icon(l + 2, 23, 40, tex, 'ffffffff', f)]
    o.append(lab(10, 79, w - 15, 24, '[UPPERCASE][B]%s[/B][/UPPERCASE]' % name, 'pl_cap_16', 'ffffffff', 'center', f, True))
    move = '<animation effect="slide" end="%d,0" time="0" condition="%s">Conditional</animation>' % (-shift, LIVE) if shift else ''
    return group(x, 0, ''.join(o), only, move, w, 115)


FLAG = '!Skin.HasSetting(aeon.osd.noflags) + System.AddonIsEnabled(resource.images.languageflags.rounded) + !String.IsEmpty(VideoPlayer.AudioLanguage)'


def cell2(i, x, w):
    tex, name, value, acts, need, s = TOOLS[i]
    key = 7005 if i in (70051, 70052) else i
    only = '' if key in ROW2 and key in ROW2L else (LIVE if key in ROW2L else '!' + LIVE)
    if key == 7005:
        only = TINY if i == 70052 else '!' + TINY
    f, n = on(i), '!' + on(i)
    il, it, tl, tw = 43 - s // 2, 61 - s // 2, 74, w - 82
    o = [img(0, 0, 1, 123, SOFT) if x else '', button(i, w, 123, acts, need, nav2(i))]
    flag = i == 70049
    o += [icon(il, it, s, tex, 'd9ffffff', both(need, n)), icon(il, it, s, tex, DIM, '!' + need) if need else '',
          icon(il, it, s, tex, 'ffffffff', f + (' + ![%s]' % FLAG if flag else ''))]
    if flag:                                     # the rounded flag of the language you hear, while the button has the focus
        o.append('<control type="image"><left>%d</left><top>%d</top><width>44</width><height>44</height><aspectratio>keep</aspectratio>'
                 '<texture>$INFO[VideoPlayer.AudioLanguage,resource://resource.images.languageflags.rounded/,.png]</texture>%s</control>' % (21, 39, vis(f + ' + ' + FLAG)))
    said = '[UPPERCASE][B]%s[/B][/UPPERCASE]' % name
    more = '[UPPERCASE][B]%s$INFO[VideoPlayer.AudioLanguage,  ·  ][/B][/UPPERCASE]' % name if flag else said
    o += [lab(tl, 27, tw, 30, said, 'pl_cap_16', 'a8ffffff', 'left', both(need, n)), lab(tl, 27, tw, 30, more, 'pl_cap_16', 'd9ffffff', 'left', f, True),
          lab(tl, 57, tw, 34, value, 'pl_cap_21', 'ffffffff', 'left', both(need, n)), lab(tl, 57, tw, 34, value, 'pl_cap_21', 'ffffffff', 'left', f, True)]
    if need:
        o += [lab(tl, 27, tw, 30, said, 'pl_cap_16', DIM, 'left', '!' + need), lab(tl, 57, tw, 34, value, 'pl_cap_21', DIM, 'left', '!' + need)]
    return group(x, 0, ''.join(o), only, '', w, 123)


# ------------------------------------------------------------------ the controls
def times(h):
    """now / total (or -left, or the end, as chosen); fixed widths, so nothing beside it moves every second"""
    long_ = 'Integer.IsGreater(Player.Duration(hours),0)'
    return [lab(0, 0, 286, h, '$VAR[FGO_Time]', 'pl_ui_28_bold', align='right', v='!%s + %s' % (LIVE, long_)),
            lab(0, 0, 196, h, '$VAR[FGO_Time]', 'pl_ui_28_bold', align='right', v='!%s + !%s' % (LIVE, long_)),
            auto(320, h, '$INFO[VideoPlayer.StartTime][COLOR 99ffffff]$INFO[VideoPlayer.EndTime, – ][/COLOR]', 'pl_ui_28_bold', v=LIVE)]


def facts(left, t, h, title_max, small):
    """title | year | genre | certificate; an episode: title | code | certificate; Live TV: programme | channel | LIVE.
    What Skippy or the player has to say at the right pushes the genre and the certificate out."""
    c = 'bdffffff'
    ep = '!String.IsEmpty(VideoPlayer.TVShowTitle) + !String.IsEmpty(VideoPlayer.Episode)'
    film = '![%s] + !%s' % (ep, LIVE)
    room = '!$EXP[FGO_HasSlot]'
    f = 'pl_ui_32'
    if small:
        it = [auto(640, h, '$VAR[FG_OSDCardTitle]', 'pl_serif_32', v='!$EXP[AGOSD_ShowBedtime]', scroll=True),
              auto(title_max, h, '$VAR[FG_OSDCardTitle]', 'pl_serif_32', v='$EXP[AGOSD_ShowBedtime]', scroll=True)]
    else:
        it = [auto(title_max, h, '$VAR[FG_OSDCardTitle]', 'pl_serif_32', scroll=True)]
    trailer = '$EXP[Aeon_OSD_Trailer]'
    year = film + ' + !%s + !String.IsEmpty(VideoPlayer.Year)' % trailer
    it += [rule(h, trailer), auto(300, h, '$LOCALIZE[20410]', f, c, trailer), rule(h, year), auto(120, h, '$INFO[VideoPlayer.Year]', f, c, year),
           rule(h, ep + ' + !' + LIVE), auto(200, h, '$VAR[OSD_EpisodeCode]', f, c, ep + ' + !' + LIVE),
           rule(h, LIVE + ' + !String.IsEmpty(VideoPlayer.ChannelName)'), auto(320, h, '$INFO[VideoPlayer.ChannelName]', f, c, LIVE + ' + !String.IsEmpty(VideoPlayer.ChannelName)', True)]
    if small:
        ch = '[%s | [!Integer.IsGreater(Player.ChapterCount,1) + $EXP[OSD_HasSkChapters]]] + !%s' % (CHAP, LIVE)
        it += [rule(h, ch), auto(300, h, '$VAR[FGO_ChapterLine]', f, c, ch)]
    else:
        g = '%s + !%s + %s + !String.IsEmpty(VideoPlayer.Genre)' % (film, trailer, room)
        m = '!%s + !%s + %s + !String.IsEmpty(VideoPlayer.mpaa)' % (LIVE, trailer, room)
        it += [rule(h, g), auto(400, h, '$INFO[VideoPlayer.Genre]', f, c, g), rule(h, m), auto(140, h, '$VAR[FGO_Rating]', f, c, m + ' + ![%s]' % ep), auto(240, h, '$VAR[FGO_Rating]', f, c, m + ' + ' + ep)]
    on_air = LIVE + ' + !Player.IsTimeshifting'
    it.append(group(0, (h - 32) // 2, img(0, 0, 92, 32, 'ffe5484d') + icon(14, 12, 8, 'fg/circle.png', 'ffffffff') +
                    lab(30, 0, 56, 32, '[B][UPPERCASE]%s[/UPPERCASE][/B]' % addon(32477), 'pl_cap_16'), on_air, '', 92, 32))
    return it


def header():
    o = [auto(420, 64, '[UPPERCASE]$LOCALIZE[31017][/UPPERCASE]', 'pl_ui_24_semibold', 'bfffffff'), rule(64, 'Player.HasVideo'),
         art(0, -2, 330, 68, '$VAR[FG_OSDLogo]', '$EXP[FG_NPLogo]', 'left'),
         auto(760, 64, '[B]$VAR[Aeon_OSD_Title][/B]', 'pl_ui_24', 'ffffffff', '!$EXP[FG_NPLogo]', True)]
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
    items = [box(100, '$INFO[VideoPlayer.Tagline]', 'pl_title_40', 'ffffffff', tagl), gap(20, tagl + ' + ' + plot),
             box(156, '$INFO[VideoPlayer.Plot]', 'pl_ui_26_tall', 'ebffffff', plot, '<autoscroll delay="8000" time="3000" repeat="8000">true</autoscroll>'),
             gap(22, '[%s] | [%s]' % (d, c)), img(0, 0, 760, 1, '40ffffff', v='[%s] | [%s]' % (d, c)), gap(16, '[%s] | [%s]' % (d, c)),
             who('$LOCALIZE[20339]', '$INFO[VideoPlayer.Director]', d), gap(4, '%s + %s' % (d, c)), who('$LOCALIZE[206]', '$INFO[Window(Home).Property(aeon.osd.cast)]', c)]
    text = ('<control type="grouplist"><left>96</left><top>200</top><width>760</width><height>472</height><orientation>vertical</orientation><align>bottom</align><itemgap>0</itemgap>%s</control>' % ''.join(items))
    return group(0, 0, img(0, 0, 1400, 1080, 'ff000000', 'fg/fgs_vig.png') + text, '$EXP[FGO_Vig]', FADE)


def tile(w, h, t):
    """the poster flush in the corner; Live TV: the channel"""
    s = h >= 300
    return (art(0, t, w, h, '$VAR[Aeon_OSD_Poster]', '!' + LIVE) +
            group(0, t, img(0, 0, w, h, '12ffffff') + art(*((40, 90, 160, 110) if s else (13, 22, 70, 50)), info='$INFO[VideoPlayer.Cover]', how='center') +
                  lab(0, 236 if s else 88, w, 44 if s else 34, '$INFO[VideoPlayer.ChannelNumberLabel]', 'pl_ui_30_semibold' if s else 'pl_ui_24_semibold', align='center'), LIVE, '', w, h) +
            img(w, t, 1, h, HAIR))


def controls(poster):
    L = 240 if poster else 0
    b = L + 1 if poster else 0
    w = 1920 - b
    cw = 280 if poster else 320
    xs = [i * cw for i in range(6)]
    ws = [cw] * 5 + [w - 5 * cw]
    o = [shade(560, 520, 'bf', True), shade(0, 220, 'c7'), vignette(), header(),
         group(0, 0, '<include>FG_ClockCapsuleEnds</include>', '!Skin.HasSetting(aeon.osd.noclock)'), img(0, T, 1920, 1080 - T, FROST)]
    if poster:
        o.append(tile(240, 360, T))
    o.append(timeline(b, T + 8, w, '[Control.HasFocus(87) | $EXP[OSD_SeekActive]]'))
    o.append(frame(b, T, w, 28, '$VAR[FG_SeekRing]', on(87)))
    o.append(row(L + 25 if poster else 24, T + 28, 1330, 92, facts(L + 25, T + 28, 92, 560, False)))
    slot = [auto(460, 92, '$VAR[FGO_Slot]', 'pl_ui_24', 'e0ffffff', '$EXP[FGO_HasSlot]', True), rule(92, '$EXP[FGO_HasSlot]')]
    o.append(row(1000, T + 28, 860, 92, slot + times(92), 'right'))
    o.append(img(b, 840, w, 1, HAIR) + img(b, 956, w, 1, HAIR))
    first = ''.join(cell1(i, xs[ROW1.index(i) if i in ROW1 else ROW1L.index(i)], ws[ROW1.index(i) if i in ROW1 else ROW1L.index(i)],
                          cw if i in ROW1 and i in ROW1L else 0) for i in ROW1 + [x for x in ROW1L if x not in ROW1])
    second = ''.join(cell2(i, xs[k], ws[k]) for k, i in ((0, 70046), (1, 70049), (2, 70048), (2, 70054), (3, 70044), (3, 70055), (4, 70043), (5, 70051), (5, 70052)))
    o.append('<control type="group" id="200">%s%s</control>' % (group(b, 841, first), group(b, 957, second)))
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
                   '$EXP[FG_SkipAsk] + !$EXP[FGO_TrickOn]', rise).replace('<left>0</left><top>0</top>', '<left>1436</left><top>%d</top>' % (T - 64), 1))
    return ''.join(o)


# ------------------------------------------------------------------ the small seek bar (skipping, paused)
def small(poster):
    L = 96 if poster else 0
    b = L + 1 if poster else 0
    w = 1920 - b
    x = 241 if poster else 144                   # the title starts where it does in the full controls
    o = [shade(740, 340, 'cc', True), img(0, TS, 1920, 144, FROST)]
    if poster:
        o.append(tile(96, 144, TS))
    o.append(timeline(b, TS + 8, w, '$EXP[OSD_SeekActive]'))
    # where midnight / your bedtime falls: a tick through the line with the moon under it
    ticks = ''.join('<animation effect="slide" end="%.2f,0" time="0" condition="String.IsEqual(Window(Home).Property(aeon.bedpct),%d)">Conditional</animation>' % (w * n / 100.0, n) for n in range(1, 100))
    o.append(group(b - 2, TS, img(0, 0, 4, 28, 'ffffffff') + icon(-8, 31, 20, 'aeon/icons/moon.png', 'd9ffffff'),
                   '$EXP[AGOSD_ShowBedtime] + !String.IsEmpty(Window(Home).Property(aeon.bedpct)) + !' + LIVE, ticks))
    sw = x - 1 - b                               # the state: what the player is doing
    seek, busy = '$EXP[FGO_Skipping]', 'Player.Caching'
    plain = '!Player.Caching + !Player.Paused + !' + seek          # just playing: no word, so the icon in the middle
    st = [icon((sw - 40) // 2, 16, 40, '$VAR[FGO_StateIcon]', 'ffffffff', '[Player.Paused + !Player.Caching] | ' + seek),
          icon((sw - 40) // 2, 38, 40, 'aeon/icons/play.png', 'ffffffff', plain),
          lab(0, 14, sw, 44, '$INFO[Player.CacheLevel,,%]', 'pl_ui_28_bold', align='center', v=busy + ' + !' + seek),
          lab(4, 64, sw - 8, 30, '$VAR[FGO_StateText]', 'pl_small_20_bold', align='center', v=seek, scroll=True),
          lab(4, 64, sw - 8, 30, '[UPPERCASE][B]$VAR[FGO_StateText][/B][/UPPERCASE]', 'pl_cap_16', align='center', v='!' + seek, scroll=True)]
    o.append(group(b, TS + 28, ''.join(st)) + img(x - 1, TS + 28, 1, 116, SOFT))
    o.append(row(x + 24, TS + 28, 1200, 116, facts(x + 24, TS + 28, 116, 400, True)))
    ends = '!String.IsEmpty(Player.FinishTime) + !' + LIVE
    o.append(row(1000, TS + 28, 860, 116, [auto(560, 116, '$VAR[FGO_EndLine]', 'pl_ui_24', 'bdffffff', ends, True), rule(116, ends)] + times(116), 'right'))
    return ''.join(o)


# ------------------------------------------------------------------ the trickplay picture
def trick(poster):
    """a square box standing on the bar's top edge, centred on the marker, the time under the picture; 158 high for
    wide films, 198 for 16:9. Positions: 101 slides on Trickplay.PreviewSlot, as service.trickplay wants them."""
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
        w = 1920 - b
        slides = ''.join('<animation effect="slide" end="%d,0" time="0" condition="String.IsEqual(Window.Property(Trickplay.PreviewSlot),%d)">Conditional</animation>'
                         % (min(1568, max(0, round(b + w * s / 100.0 - 176))), s) for s in range(101))
        return ('<control type="group" id="%d"><visible>%s</visible><left>0</left><top>%d</top><width>352</width><height>240</height><zorder>10</zorder>'
                '<colordiffuse>$INFO[Window.Property(Trickplay.PreviewColorDiffuse)]</colordiffuse>%s%s%s%s</control>' % (gid, both(seen, v), top - 240, slides, extra, fade, inner))
    if poster:
        return at(94103, 241, T, 'Window.IsVisible(videoosd)') + at(94104, 97, TS, '!Window.IsVisible(videoosd)')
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
        '\t<!-- plot and people beside the controls: always / while paused (default) / never; not while you skip -->\n',
        exp('FGO_Vig', '[String.IsEqual(Skin.String(aeon.osd.vig),always) | [String.IsEmpty(Skin.String(aeon.osd.vig)) + Player.Paused]] + !$EXP[OSD_SeekActive] + !$EXP[FG_OSDLive] + '
            '!$EXP[Aeon_OSD_Trailer] + [!String.IsEmpty(VideoPlayer.Plot) | !String.IsEmpty(VideoPlayer.Tagline)]'),
        # ... and so far to the right that its picture reaches the skip button (from x 1436)
        exp('FGO_TrickOn', '[String.IsEqual(Window(seekbar).Property(Trickplay.PreviewVisible),true) + Integer.IsGreater(Window(seekbar).Property(Trickplay.PreviewSlot),60)]'),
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
        # Kodi's library says "Rated TV-MA"
        var('FGO_Rating', *([('String.StartsWith(VideoPlayer.mpaa,Rated %s)' % r, r) for r in ('TV-MA', 'TV-14', 'TV-PG', 'TV-Y7', 'TV-Y', 'TV-G')] + [('', '$VAR[OSD_MPAA]')])),
        var('FGO_Info', (LIVE, '$LOCALIZE[31179]'), ('', addon(S_CAST))),
        var('FGO_Time', ('', '$VAR[OSD_SeekTimeLabel] [COLOR 99ffffff]/ $VAR[Aeon_OSD_Total][/COLOR]')),
        var('FGO_EndLine', ('!String.IsEmpty(Player.FinishTime)', '$LOCALIZE[31030] $INFO[Player.FinishTime]$VAR[AG_BedLine]')),
        var('FGO_Subs', ('!VideoPlayer.HasSubtitles', '$LOCALIZE[231]'), ('!VideoPlayer.SubtitlesEnabled', '$LOCALIZE[31548]'),
            ('!String.IsEmpty(Window(Home).Property(aeon.osd.subs))', '$INFO[Window(Home).Property(aeon.osd.subs)]'),
            ('!String.IsEmpty(VideoPlayer.SubtitlesLanguage)', '$INFO[VideoPlayer.SubtitlesLanguage]'), ('', '$LOCALIZE[31547]')),
        var('FGO_Audio', ('!String.IsEmpty(VideoPlayer.AudioCodec)', '$VAR[OSD_FlagAudio]'), ('!String.IsEmpty(VideoPlayer.AudioLanguage)', '$INFO[VideoPlayer.AudioLanguage]'), ('', '$LOCALIZE[231]')),
        '\t<!-- Kodi writes a chapter below 10 as 05 -->\n',
        var('FGO_Ch', *([('Integer.IsEqual(Player.Chapter,%d)' % n, str(n)) for n in range(1, 10)] + [('', '$INFO[Player.Chapter]')])),
        var('FGO_ChAll', *([('Integer.IsEqual(Player.ChapterCount,%d)' % n, str(n)) for n in range(1, 10)] + [('', '$INFO[Player.ChapterCount]')])),
        var('FGO_ChapterLine', (CHAP, '$LOCALIZE[21396] $VAR[FGO_Ch] / $VAR[FGO_ChAll]'), ('', '$VAR[FG_OSDChapter]')),
        '\t<!-- chapters from a side file (aeon.sk.*) are on the line, but Kodi\'s chapter window cannot list them: shown, dimmed -->\n',
        var('FGO_Chapter', (CHAP, '$VAR[FGO_Ch] %s $VAR[FGO_ChAll]' % addon(32285)),
            ('$EXP[OSD_HasSkChapters]', '$INFO[Window(Home).Property(aeon.sk.part)] %s $INFO[Window(Home).Property(aeon.sk.count)]' % addon(32285)), ('', '$LOCALIZE[231]')),
        var('FGO_StateIcon', ('Player.Rewinding | String.StartsWith(Player.SeekStepSize,-) | [String.IsEmpty(Player.SeekStepSize) + Player.HasPerformedSeek(3) + String.StartsWith(Player.SeekOffset,-)]', 'aeon/icons/rewind.png'),
            ('$EXP[FGO_Skipping]', 'aeon/icons/forward.png'), ('Player.Paused', 'aeon/icons/pause.png'), ('', 'aeon/icons/play.png')),
        var('FGO_StateText', ('!String.IsEmpty(Player.SeekNumeric)', '$INFO[Player.SeekNumeric]'), ('!String.IsEmpty(Player.SeekStepSize)', '$INFO[Player.SeekStepSize]'),
            ('Player.Forwarding | Player.Rewinding', '$VAR[OSD_Speed]'), ('Player.HasPerformedSeek(3) + !String.IsEmpty(Player.SeekOffset)', '$INFO[Player.SeekOffset]'),
            ('Player.Caching', '$LOCALIZE[31355]'), ('Player.Paused', '$LOCALIZE[31356]')),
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
    for new, size, like, tall in (('ui_32', 32, 'ui_28', ''), ('title_40', 40, 'title_50', ''), ('ui_26_tall', 26, 'ui_26', '<linespacing>1.23</linespacing>')):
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


def hooks():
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
    # the dialog sits at 1400,834; Fusion's small bar starts at 936, the times end at 1860
    t = t.replace(g, '\t\t\t%s<control type="group">\n\t\t\t\t<left>36</left><top>38</top>\n\t\t\t\t<visible>$EXP[FGS] + ![Window.IsVisible(seekbar) + $EXP[FGO_TrickOn]]</visible>\n'
                     '\t\t\t\t<include content="FGO_Skip"><param name="lit" value="Control.HasFocus(10)"/></include>\n'
                     '\t\t\t\t%s\n\t\t\t</control>\n' % (MARK, group(0, 0, edge, '$EXP[FG_SkipGlass] + !Window.IsVisible(seekbar)')) + g)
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
    # first choice Always (was: empty), the middle one While paused = the default (was: 5), Never stays
    x = x.replace('String.IsEmpty(Skin.String(aeon.pausebar))', '@A@').replace('String.IsEqual(Skin.String(aeon.pausebar),5)', '@P@')
    x = x.replace('Skin.Reset(aeon.pausebar)', '@SA@').replace('Skin.SetString(aeon.pausebar,5)', '@SP@').replace('aeon.pausebar', 'aeon.osd.vig')
    for k, v in (('@A@', 'String.IsEqual(Skin.String(aeon.osd.vig),always)'), ('@P@', 'String.IsEmpty(Skin.String(aeon.osd.vig))'),
                 ('@SA@', 'Skin.SetString(aeon.osd.vig,always)'), ('@SP@', 'Skin.Reset(aeon.osd.vig)')):
        assert k in x, k
        x = x.replace(k, v)
    x = x.replace('<label>5 s</label>', '<label>$LOCALIZE[112]</label>')
    t = sr.insert_after(t, AFTER, x)
    t = sr.set_item_visible(t, ROW, '$EXP[FGS]')
    wr(p, sr.renav(t, LIST))
    q = os.path.join(D, 'Includes_Settings.xml')
    h = sr.add_help(rd(q), ROW, S_HELP)
    disc = '\t\t<value condition="Control.HasFocus(9725) + $EXP[FGS]">%s</value>\n' % addon(S_DISC)
    if disc not in h:                            # the disc has no place in this design: the row says so
        i = h.index('\n', h.index('<variable name="Dlg_SkinHelp">')) + 1
        h = h[:i] + disc + h[i:]
    wr(q, h)


def main():
    pictures()
    fonts()
    include_file()
    hooks()
    settings()
    import xml.dom.minidom
    for f in (OUT, 'Includes.xml', 'Includes_Aeon_OSD.xml', 'DialogSeekBar.xml', 'Custom_1167_SkippySkip.xml', 'SkinSettings.xml', 'Includes_Settings.xml', 'Font.xml'):
        xml.dom.minidom.parse(os.path.join(D, f))
    t = rd(os.path.join(D, OUT))
    print('fgsosd:', len(t) // 1024, 'KB,', t.count('<control '), 'controls')


if __name__ == '__main__':
    main()
