# -*- coding: utf-8 -*-
"""0.59.1 TV / radio guide in Aeon and Aeon Glass (Fused Glass and Fusion are not touched).
Was: a 300 px channel column that cut every name ("NO| VIASAT ..."), a cut date, titles only in the cells, no days and
two lines about the programme. Now, square and flush like the rest of Aeon:
- a strip of eight days (9071-9078, the labels come from the helper: livetv.Days), Up from the grid lands on the day
  that is shown, Down from the sort row goes through it;
- a 420 px channel column: number, logo, the whole name on up to two lines; the date is no longer cut;
- the cells carry the programme's times under its title; what is on now is lighter, what is over is dimmer;
- a taller panel for the focused programme: big title, date / time / length / genre / channel, a bar with how far it
  is, three lines of plot.
Writes 1080i/Includes_AeonGuide.xml, changes MyPVRGuide.xml, Includes_Misc.xml and Includes.xml. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
W = 'common/white.png'
X, FULL, CHW = 120, 1680, 420                 # page margin, page width, channel column
DAYS_T, DAYS_H = 246, 48
GRID_T, RULER, ROW, ROWS = 300, 45, 60, 8
GRID_H = RULER + ROW * ROWS                   # 525 -> 825
FOOT_T, FOOT_H = 831, 209                     # -> 1040
GD = '[Window.IsActive(TVGuide) | Window.IsActive(RadioGuide)]'
OLD = '!Skin.HasSetting(aeon.fglass)'


def c(kind, l, t, w, h, body='', cid=None):
    return ('<control type="%s"%s><left>%s</left><top>%s</top><width>%s</width><height>%s</height>%s</control>'
            % (kind, ' id="%s"' % cid if cid else '', l, t, w, h, body))


def tex(col, name=W, border=None):
    return '<texture%s colordiffuse="%s">%s</texture>' % (' border="%s"' % border if border else '', col, name)


def label(l, t, w, h, font, col, text, cid=None, extra=''):
    return c('label', l, t, w, h, '<aligny>center</aligny><font>%s</font><textcolor>%s</textcolor><label>%s</label>%s'
             % (font, col, text, extra), cid)


def vis(cond):
    return '<visible>%s</visible>' % cond


# ---------------------------------------------------------------- the days
def days():
    first = FULL - 7 * 196
    o = ['<include name="AeonGuide_Days">',
         '<control type="group" id="9070"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>' % (X, DAYS_T, FULL, DAYS_H),
         '<visible>Integer.IsGreater(Container(50).NumItems,0)</visible>',
         '<onup>9001</onup><ondown>9100</ondown><onback>9100</onback>']
    left = 0
    for n in range(1, 9):
        w = first if n == 1 else 196
        cur = 'String.IsEqual(Window(Home).Property(aeon.gd.cur),%d)' % n
        bid = 9070 + n
        o.append(c('image', left, 0, w, DAYS_H, tex('$VAR[AeonGuide_DayFill]') + vis(cur + ' + !Control.HasFocus(%d)' % bid)))
        o.append('<control type="button" id="%d"><left>%d</left><top>0</top><width>%d</width><height>%d</height>' % (bid, left, w, DAYS_H) +
                 '<label>$INFO[Window(Home).Property(aeon.gd.d%d)]</label><font>small_20_semibold</font><align>center</align><aligny>center</aligny>' % n +
                 '<textcolor>$VAR[AeonGuide_DayInk%d]</textcolor><focusedcolor>$VAR[Aeon_OnBarInk]</focusedcolor>' % n +
                 '<include>FG_SubNavFocus</include><texturenofocus />' +
                 '<onleft>%s</onleft><onright>%s</onright>' % ('noop' if n == 1 else bid - 1, 'noop' if n == 8 else bid + 1) +
                 '<onup>9001</onup><ondown>9100</ondown><onback>9100</onback>' +
                 '<onclick>PVR.EpgGridControl(CurrentProgramme)</onclick>' + '<onclick>PVR.EpgGridControl(+24)</onclick>' * (n - 1) +
                 '<onclick>SetFocus(9100)</onclick></control>')
        o.append(c('image', left, DAYS_H - 3, w, 3, tex('$VAR[AG_Accent]') + vis(cur + ' + !Control.HasFocus(%d)' % bid)))
        if n < 8:
            o.append(c('image', left + w - 1, 10, 1, DAYS_H - 20, tex('$VAR[AG_Line]')))
        left += w
    assert left == FULL, left
    o.append('</control></include>')
    for n in range(1, 9):
        o.append('<variable name="AeonGuide_DayInk%d"><value condition="String.IsEqual(Window(Home).Property(aeon.gd.cur),%d)">$VAR[AG_Ink]</value><value>$VAR[AG_Ink2]</value></variable>' % (n, n))
    o.append('<variable name="AeonGuide_DayFill"><value condition="Skin.HasSetting(aeon.vglass)">1effffff</value><value>x_surface</value></variable>')
    return o


# ---------------------------------------------------------------- the grid
def grid():
    return ['<include name="AeonGuide_Grid"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>' % (X, GRID_T, FULL, GRID_H),
            '<timeblocks>30</timeblocks><rulerunit>6</rulerunit>',
            '<progresstexture border="0,0,2,0" colordiffuse="1cffffff">misc/epg_now.png</progresstexture></include>']


def channel(focus):
    dim = '$VAR[Misc_EpgChInk]' if focus else '$VAR[AG_Ink3]'
    ink = '$VAR[Misc_EpgChName]' if focus else '$VAR[AG_Ink2]'
    o = ['<%schannellayout height="%d" width="%d">' % ('focused' if focus else '', ROW, CHW)]
    if focus:
        o.append(c('image', 0, 0, CHW, ROW, tex('14ffffff') + vis('Control.HasFocus(50)')))
        o.append(c('image', 0, 0, 'list_bar_w', ROW, tex('$VAR[AG_FocusFill]') + vis('Control.HasFocus(50)')))
    o.append(c('image', 10, 26, 8, 8, tex('ffe5484d', 'fg/circle.png') + vis('ListItem.IsPlaying')))
    o.append(label(24, 0, 56, ROW, 'num_20', dim, '$INFO[ListItem.ChannelNumberLabel]'))
    o.append(c('image', 82, 8, 72, 44, '<aspectratio>keep</aspectratio><texture background="true">$INFO[ListItem.Icon]</texture>'))
    o.append(c('textbox', 168, 5, 244, 50, '<aligny>center</aligny><font>%s</font><textcolor>%s</textcolor><label>$INFO[ListItem.ChannelName]</label>'
               % ('un_small_20', ink)))
    o.append(c('image', 0, ROW - 1, CHW, 1, tex('$VAR[AG_Line]', 'common/hairline.png')))
    o.append('</%schannellayout>' % ('focused' if focus else ''))
    return o


def layouts():
    past = 'Integer.IsEqual(ListItem.Progress,100)'
    now = 'Integer.IsGreater(ListItem.Progress,0) + Integer.IsLess(ListItem.Progress,100)'
    none = 'String.IsEmpty(ListItem.Label)'
    times = '$INFO[ListItem.StartTime]$INFO[ListItem.EndTime,–,]'
    o = ['<include name="AeonGuide_Layouts">',
         '<rulerlayout height="%d" width="252">' % RULER,
         c('image', 0, 0, 1, RULER, tex('$VAR[AG_Line2]', 'common/hairline_v.png') + vis('String.Contains(ListItem.Label,:)')),
         label(12, 0, 236, RULER, 'cap_20', '$VAR[AG_Ink2]', '$INFO[ListItem.Label]', extra=vis('String.Contains(ListItem.Label,:)')),
         label(24, 0, CHW - 36, RULER, 'cap_20', '$VAR[AG_Ink]', '$INFO[ListItem.Label]', extra=vis('!String.Contains(ListItem.Label,:)')),
         '</rulerlayout>']
    o += channel(False) + channel(True)
    # the controls with an id are stretched to the programme's length by Kodi, the 40 px here is the shortest one
    o += ['<itemlayout height="%d" width="40">' % ROW,
          c('image', 0, 0, 40, ROW, tex('12ffffff') + vis(now), 3),
          c('image', 0, 0, 40, ROW, tex('$VAR[AG_Line]', 'common/rect_outline_1.png', 10), 2),
          label(12, 6, 20, 27, 'small_20_semibold', '$VAR[AG_Ink]', '$INFO[ListItem.Label]', 1, vis('!' + past)),
          label(12, 32, 20, 22, 'cap_16', '$VAR[AG_Ink3]', times, 4, vis('!%s + !%s' % (past, none))),
          label(12, 6, 20, 27, 'small_20', '$VAR[AG_Ink3]', '$INFO[ListItem.Label]', 5, vis(past)),
          label(12, 32, 20, 22, 'cap_16', '$VAR[AG_Ink3]', times, 6, vis('%s + !%s' % (past, none))),
          label(12, 0, 20, ROW, 'small_20', '$VAR[AG_Ink3]', '$LOCALIZE[19055]', 7, vis(none)),
          '</itemlayout>',
          '<focusedlayout height="%d" width="40">' % ROW,
          '<control type="image" id="2"><left>0</left><top>0</top><width>40</width><height>%d</height><include>FG_EpgCellFocus</include><visible>Control.HasFocus(50)</visible></control>' % ROW,
          '<control type="image" id="3"><left>0</left><top>0</top><width>40</width><height>%d</height><include>FG_EpgCellIdle</include><visible>!Control.HasFocus(50)</visible></control>' % ROW]
    for i, (cond, ink, sub) in enumerate((('Control.HasFocus(50)', '$VAR[Misc_EpgOnInk]', '$VAR[Misc_EpgOnInk]'),
                                          ('!Control.HasFocus(50)', '$VAR[AG_Ink]', '$VAR[AG_Ink3]'))):
        sel = '<selectedcolor>%s</selectedcolor>' % ink
        o.append(label(12, 6, 20, 27, 'small_20_semibold', ink, '$INFO[ListItem.Label]', (1, 5)[i], sel + vis('%s + !%s' % (cond, none))))
        o.append(label(12, 32, 20, 22, 'cap_16', sub, times, (4, 6)[i], sel + vis('%s + !%s' % (cond, none))))
        o.append(label(12, 0, 20, ROW, 'small_20', ink, '$LOCALIZE[19055]', (7, 8)[i], sel + vis('%s + %s' % (cond, none))))
    o.append('</focusedlayout></include>')
    return o


# ---------------------------------------------------------------- the focused programme
def foot():
    P = 'ListItem.'          # the programme in focus; Container(50).ListItem is the channel (its programme on now)
    on = 'Integer.IsGreater(%sProgress,0) + Integer.IsLess(%sProgress,100)' % (P, P)
    line = ('$INFO[%sStartDate,,  ·  ]$INFO[%sStartTime]$INFO[%sEndTime,–,]$INFO[%sDuration(mins),  ·  , $ADDON[skin.aeon.fuse 32220]]'
            '$INFO[%sGenre,  ·  ,]$INFO[%sChannelName,  ·  ,]') % (P, P, P, P, P, P)
    return ['<include name="AeonGuide_Foot">',
            '<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>' % (X, FOOT_T, FULL, FOOT_H),
            '<visible>Control.IsVisible(50) + Integer.IsGreater(Container(50).NumItems,0)</visible>',
            c('image', 0, 0, FULL, 1, tex('$VAR[AG_Line]', 'common/hairline.png') + vis('Skin.HasSetting(aeon.vglass)')),
            label(24, 16, FULL - 48, 46, 'un_lb_ui_28_bold', '$VAR[AG_Ink]', '$VAR[FG_EpgHeadTitle]$INFO[%sEpisodeName,  ·  ,]' % P, extra='<scroll>true</scroll>'),
            '<control type="grouplist"><left>24</left><top>64</top><width>%d</width><height>30</height><orientation>horizontal</orientation><itemgap>16</itemgap><usecontrolcoords>true</usecontrolcoords>' % (FULL - 48),
            # "Now" and how far it is, only while it is on
            '<control type="label"><width>auto</width><height>30</height><aligny>center</aligny><font>small_20_bold</font><textcolor>$VAR[AG_Accent]</textcolor><label>$LOCALIZE[31324]</label>%s</control>' % vis(on),
            '<control type="progress"><top>13</top><width>220</width><height>4</height><info>%sProgress</info><texturebg colordiffuse="$VAR[AG_Line2]">common/white.png</texturebg><lefttexture /><midtexture colordiffuse="$VAR[AG_Accent]">common/white.png</midtexture><righttexture /><overlaytexture />%s</control>' % (P, vis(on)),
            '<control type="label"><width max="1340">auto</width><height>30</height><aligny>center</aligny><font>un_small_20_semibold</font><textcolor>$VAR[AG_Ink2]</textcolor><label>%s</label></control>' % line,
            '</control>',
            c('textbox', 24, 102, FULL - 48, 90, '<font>body_24</font><textcolor>$VAR[AG_Ink]</textcolor><label>$INFO[%sPlot]</label><autoscroll delay="6000" time="3000" repeat="10000">true</autoscroll>' % P),
            '</control></include>']


def shade():
    """Aeon's own tones under the guide (Aeon Glass keeps its picture): drawn by the guide, no longer by the TV frame"""
    b = [(DAYS_T, DAYS_H, 0, FULL, 'x_deep'), (GRID_T, GRID_H, 0, FULL, 'x_surface'), (GRID_T, RULER, 0, FULL, 'x_deep'),
         (GRID_T + RULER, GRID_H - RULER, 0, CHW, 'x_column'), (FOOT_T, FOOT_H, 0, FULL, 'x_deep')]
    return (['<include name="AeonGuide_Shade"><control type="group"><left>%d</left><visible>!Skin.HasSetting(aeon.vglass)</visible>' % X] +
            [c('image', l, t, w, h, tex(col)) for t, h, l, w, col in b] + ['</control></include>'])


def write_includes():
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<!-- 0.59.1: written by _src/aeonguide_0591.py -->', '<includes>']
    for part in (days(), grid(), layouts(), foot(), shade()):
        o += ['\t' + x for x in part]
    o.append('</includes>')
    save('Includes_AeonGuide.xml', '\n'.join(o) + '\n')


def load(name):
    return io.open(os.path.join(D, name), encoding='utf-8').read()


def save(name, text):
    p = os.path.join(D, name)
    if os.path.exists(p) and io.open(p, encoding='utf-8').read() == text:
        return
    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
    print('aeonguide:', name)


def once(s, old, new):
    if new in s:
        return s
    if s.count(old) != 1:
        raise SystemExit('aeonguide: %d x %r' % (s.count(old), old[:90]))
    return s.replace(old, new)


def window():
    s = load('MyPVRGuide.xml')
    s = once(s, '\t\t<include condition="Skin.HasSetting(aeon.fglass)">FG_PVRGuideBack</include>\n',
             '\t\t<include condition="Skin.HasSetting(aeon.fglass)">FG_PVRGuideBack</include>\n'
             '\t\t<!-- 0.59.1 Aeon and Aeon Glass: days, grid, focused programme: _src/aeonguide_0591.py -->\n'
             '\t\t<include condition="!Skin.HasSetting(aeon.fglass)">AeonGuide_Shade</include>\n'
             '\t\t<include condition="!Skin.HasSetting(aeon.fglass)">AeonGuide_Days</include>\n')
    ups = ''.join('\t\t\t\t<onup condition="!Skin.HasSetting(aeon.fglass) + String.IsEqual(Window(Home).Property(aeon.gd.cur),%d)">%d</onup>\n' % (n, 9070 + n) for n in range(1, 9))
    s = once(s, '\t\t\t\t<onup condition="!Skin.HasSetting(aeon.fglass)">9001</onup>\n',
             ups + '\t\t\t\t<onup condition="!Skin.HasSetting(aeon.fglass)">9071</onup>\n')
    # the number being typed, over the ruler's channel column
    s = s.replace('<control type="group"><left>page_margin</left><top>misc_pvr_top</top><visible>!Skin.HasSetting(aeon.fglass) + !String.IsEmpty(PVR.ChannelNumberInput)</visible>',
                  '<control type="group"><left>page_margin</left><top>%d</top><visible>!Skin.HasSetting(aeon.fglass) + !String.IsEmpty(PVR.ChannelNumberInput)</visible>' % GRID_T)
    s = re.sub(r'(<include content="AG_Scrollbar" condition="!Skin.HasSetting\(aeon.fglass\)">\s*<param name="id" value="60"/>\s*<param name="left" value="1828"/>\s*)'
               r'<param name="top" value="\d+"/>(\s*)<param name="height" value="\d+"/>',
               lambda m: '%s<param name="top" value="%d"/>%s<param name="height" value="%d"/>' % (m.group(1), GRID_T + RULER, m.group(2), GRID_H - RULER), s)
    if 'AeonGuide_Foot' not in s:
        a = s.index('\t\t<!-- ====== selected programme -->')
        b = s.index('\t\t<include condition="Skin.HasSetting(aeon.fglass)">FGS_GuideDays</include>')
        s = s[:a] + '\t\t<include condition="!Skin.HasSetting(aeon.fglass)">AeonGuide_Foot</include>\n' + s[b:]
    save('MyPVRGuide.xml', s)


def misc():
    s = load('Includes_Misc.xml')
    s = s.replace('<include condition="!Skin.HasSetting(aeon.fglass)">Misc_EPGLayouts_old</include>', '<include condition="!Skin.HasSetting(aeon.fglass)">AeonGuide_Layouts</include>')
    s = s.replace('<include condition="!Skin.HasSetting(aeon.fglass)">FG_EpgGrid_old</include>', '<include condition="!Skin.HasSetting(aeon.fglass)">AeonGuide_Grid</include>')
    for name in ('FG_EpgGrid_old', 'Misc_EPGLayouts_old'):                      # replaced, nothing else used them
        m = re.search(r'\t<include name="%s">.*?\n\t</include>\n' % name, s, re.S)
        if m:
            s = s[:m.start()] + s[m.end():]
    # the frame's shades: the guide draws its own
    i = s.index('<!-- 0.56.57 aeonpvrshade -->')
    j = s.index('\n', i)
    line = s[i:j]
    gd = '[Window.IsActive(tvguide) | Window.IsActive(radioguide)]'
    line = line.replace(' | %s | ' % gd, ' | ')
    line = line.replace('<visible>![Window.IsActive(tvsearch) | Window.IsActive(radiosearch)]</visible>',
                        '<visible>![Window.IsActive(tvsearch) | Window.IsActive(radiosearch)] + !%s</visible>' % gd)
    line = re.sub(r'<control type="image"><left>120</left><top>292</top><width>300</width><height>608</height>.*?</control>', '', line)
    s = s[:i] + line + s[j:]
    # Down from the sort / filter row: through the days
    old = '<ondown>$PARAM[content_id]</ondown>'
    k = s.index('<include name="Misc_PVRSubNav">')
    e = s.index('<include content="AG_SubNavButton">', k)
    new = '<ondown condition="!Skin.HasSetting(aeon.fglass) + %s + Control.IsVisible(9070)">9070</ondown>' % GD
    if new not in s:
        p = s.index(old, k, e)
        s = s[:p] + new + s[p:]
    save('Includes_Misc.xml', s)


def main():
    write_includes()
    window()
    misc()
    s = load('Includes.xml')
    save('Includes.xml', once(s, '<include file="Includes_Misc.xml"/>\n', '<include file="Includes_Misc.xml"/>\n\t<include file="Includes_AeonGuide.xml"/>\n'))


if __name__ == '__main__':
    main()
