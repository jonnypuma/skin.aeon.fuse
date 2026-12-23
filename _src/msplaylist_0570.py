# -*- coding: utf-8 -*-
"""0.57.0 msplaylist: the music playlist editor and the play queue in the Aeon menu styles (Mosaic / Ledger / Bridge /
Tab slab), on the Settings-page frame of msmore_05659 (as the Event log and the TV channel manager). The user's canvas
notes (board 14, Aeon column, 2026-12-04): "needs to be remade in Aeon styles" (both).
- Playlist editor (MyMusicPlaylistEditor): the library (list 50, the view) in the left column, the playlist being
  built (list 100) in the body, the focused song in the header with its cover as the tile; the foot the two counts
  Kodi writes (labels 12 and 101) and Open / Save / Clear as cells (9000, the menu control).
- Play queue (MyPlaylist, music and video queue): the actions in the left column (9000: shuffle, repeat, save, clear),
  the queue (list 50, the view) in the body, the focused item in the header with its art as the tile, the foot what
  plays now with its progress.
Kodi's ids as in the classic windows; every other look keeps its page. Run from the skin folder after msmore_05659.py
and pvrmgr_05659.py. Repeatable."""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ms_menus as M  # noqa: E402
import msmore_05659 as MM  # noqa: E402  (frame, rows; importing writes nothing)
import pvrmgr_05659 as PM  # noqa: E402  (cells, hgroup; importing writes nothing)

R, BOX, W1, W2, W3 = M.R, M.BOX, M.W1, M.W2, M.W3
img, lab, icon, art, vis = M.img, M.lab, M.icon, M.art, M.vis
orow, glist, scrollbar, list_rows, ink, frame = MM.orow, MM.glist, MM.scrollbar, MM.list_rows, MM.ink, MM.frame
X = '1080i'
OUT = os.path.join(X, 'Includes_MenuStyles4.xml')
MARK = '<!-- 0.57.0 msplaylist -->'


def song_row(w, numbered):
    """a song row: (number,) icon, name, label2 (duration / Kodi's second label) right"""
    def row(on, cond=None):
        if on is None:
            cond = None
        o = ''
        x = 24
        if numbered:
            o += lab(24, 0, 64, R, '$INFO[ListItem.CurrentItem]', 'num_22', ink(on, W3), cond=cond)
            x = 96
        o += art(x, 12, 48, 48, '$INFO[ListItem.Icon]', cond, aspect='keep')
        x += 64
        # 0.59.0: the song's title (and artist, where there is room), not Kodi's file-style label "02. Artist - Title"
        name = '$VAR[MS_SongTitle]' + (('$VAR[MS_SongArtist]' if on else '[COLOR 8cffffff]$VAR[MS_SongArtist][/COLOR]') if numbered and w >= 800 else '')
        o += lab(x, 0, w - x - 170, R, name, 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond=cond, scroll=bool(on))
        o += lab(w - 32 - 130, 0, 130, R, '$INFO[ListItem.Label2]', 'ui_22', ink(on, W2), align='right', cond=cond)
        return o
    return row


def a_list(cid, x, y, w, rows, nav, numbered, view=False, sb=None):
    h = rows * R
    o = ('<control type="list" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s'
         '%s<scrolltime tween="cubic" easing="out">200</scrolltime>%s%s</control>'
         % (cid, x, y, w, h, nav, '<pagecontrol>%d</pagecontrol>' % sb if sb else '',
            '<viewtype label="535">list</viewtype>' if view else '', list_rows(cid, w, song_row(w, numbered))))
    if sb:
        o += scrollbar(sb, x + w, y, h, '<onleft>%d</onleft><onright>%d</onright>' % (cid, cid))
    return o


# --------------------------------------------------------------------------------------------- playlist editor
SONG = '!Window.IsActive(videoplaylist) + !%sListItem.IsFolder + !String.IsEmpty(%sListItem.Title)'
HEAD = [M.variable('MS_SongTitle', [(SONG % ('', ''), '$INFO[ListItem.Title]'), (None, '$INFO[ListItem.Label]')]),
        M.variable('MS_SongArtist', [(SONG % ('', ''), '$INFO[ListItem.Artist,  \u00b7  ,]')]),
        M.variable('MS_MPEFocus', [('Control.HasFocus(50) + ' + SONG % (('Container(50).',) * 2), '$INFO[Container(50).ListItem.Title]'),
                                   ('Control.HasFocus(50)', '$INFO[Container(50).ListItem.Label]'),
                                   ('Integer.IsGreater(Container(100).NumItems,0) + ' + SONG % (('Container(100).',) * 2), '$INFO[Container(100).ListItem.Title]'),
                                   ('Integer.IsGreater(Container(100).NumItems,0)', '$INFO[Container(100).ListItem.Label]'),
                                   (None, '$LOCALIZE[31249]')]),
        M.variable('MS_MPEKick', [('Control.HasFocus(50)', '$LOCALIZE[31204]$INFO[Container(50).ListItem.Label2,  ·  ,]'),
                                  (None, '$LOCALIZE[31249]$INFO[Container(100).ListItem.Label2,  ·  ,]')]),
        M.variable('MS_MPEPos', [('Control.HasFocus(50)', '$INFO[Container(50).CurrentItem]$INFO[Container(50).NumItems, / ,]'),
                                 ('Integer.IsGreater(Container(100).NumItems,0)', '$INFO[Container(100).CurrentItem]$INFO[Container(100).NumItems, / ,]'),
                                 (None, '')]),
        M.variable('MS_MPEArt', [('Control.HasFocus(50)', '$INFO[Container(50).ListItem.Icon]'),
                                 (None, '$INFO[Container(100).ListItem.Icon]')]),
        M.variable('MS_PLArt', [('Integer.IsGreater(Container(50).NumItems,0)', '$INFO[Container(50).ListItem.Icon]'),
                                (None, '$INFO[Player.Art(thumb)]')])]

HAS_PL = 'Integer.IsGreater(Container(100).NumItems,0)'


def mpe_left(x, y, w, rows):
    nav = ('<onup>50</onup><ondown>50</ondown><onleft>noop</onleft>'
           '<onright condition="%s">100</onright><onright condition="!%s">9000</onright>' % (HAS_PL, HAS_PL))
    return a_list(50, x, y, w, rows, nav, numbered=False, view=True, sb=60)


def mpe_body(x, y, w, rows):
    nav = '<onup>100</onup><ondown>9000</ondown><onleft>50</onleft><onright>9000</onright>'
    o = a_list(100, x, y, w, rows, nav, numbered=True, sb=61)
    o += M.textbox(x + 32, y + 18, w - 64, 2 * M.PLOT_LINE, '$LOCALIZE[31250]', 'body_24', W2, cond='!' + HAS_PL)
    return o


def mpe_foot(x, y, w):
    half = (w - 64) // 2
    o = lab(x + 32, y, 150, R, '$LOCALIZE[31204]', 'cap_20', W3)
    o += '<control type="label" id="12"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><aligny>center</aligny><font>num_22</font><textcolor>%s</textcolor></control>' % (x + 32 + 150, y, half - 150, R, W2)
    o += lab(x + 32 + half, y, 150, R, '$LOCALIZE[31249]', 'cap_20', W3)
    o += '<control type="label" id="101"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><aligny>center</aligny><font>num_22</font><textcolor>%s</textcolor></control>' % (x + 32 + half + 150, y, half - 150, R, W2)
    nav = ('<onleft>50</onleft><onright>noop</onright><onback>50</onback>'
           '<onup condition="%s">100</onup><onup condition="!%s">50</onup><ondown>50</ondown>' % (HAS_PL, HAS_PL))
    o += PM.hgroup(9000, x, y + R, w, nav,
                   PM.cell(6, 220, '$LOCALIZE[502]') + PM.cell(7, 220, '$LOCALIZE[190]') + PM.cell(8, 220, '$LOCALIZE[192]'))
    return o


MPE = dict(kick='$LOCALIZE[2]', title='$LOCALIZE[31287]', hkick='$VAR[MS_MPEKick]', htitle='$VAR[MS_MPEFocus]', pos='$VAR[MS_MPEPos]',
           left=mpe_left, body=mpe_body, foot=mpe_foot, wide=220, one_body=True)


def mpe_tile(x, y, s):
    has = '[[Control.HasFocus(50) + !String.IsEmpty(Container(50).ListItem.Icon)] | [!Control.HasFocus(50) + !String.IsEmpty(Container(100).ListItem.Icon)]]'
    return (img(x, y, s, s, 'x_deep') + art(x + 12, y + 12, s - 24, s - 24, '$VAR[MS_MPEArt]', has, aspect='keep')
            + icon(x + (s - 64) // 2, y + (s - 64) // 2, 64, 'aeon/icons/music.png', 'ffffffff', '!' + has))


MPE['tile'] = mpe_tile  # noqa: E305


# --------------------------------------------------------------------------------------------- play queue
HAS_Q = 'Integer.IsGreater(Container(50).NumItems,0)'


def pl_left(x, y, w, rows):
    hide = '<visible>%s</visible>' % HAS_Q
    rows_xml = (orow(20, w, '$VAR[Music_QueueShuffleLabel]') + orow(26, w, '$LOCALIZE[595]')
                + orow(21, w, '$LOCALIZE[190]', extra=hide) + orow(22, w, '$LOCALIZE[192]', extra=hide))
    nav = ('<onup>9000</onup><ondown>9000</ondown><onleft>noop</onleft><onback>50</onback>'
           '<onright condition="%s">50</onright><onright condition="!%s">noop</onright>' % (HAS_Q, HAS_Q))
    return glist(9000, x, y, w, 4, nav, rows_xml)


def pl_body(x, y, w, rows):
    nav = '<onup>50</onup><ondown>50</ondown><onleft>9000</onleft><onright>60</onright>'
    o = a_list(50, x, y, w, rows, nav, numbered=True, view=True, sb=60)
    o += lab(x + 32, y, w - 64, R, '$LOCALIZE[31251]', 'ui_24', W2, cond='Integer.IsEqual(Container(50).NumItems,0) + !Container.IsUpdating')
    return o


def pl_foot(x, y, w):
    play = 'Player.HasMedia'
    o = lab(x + 32, y + 8, w - 64 - 260, 56, '$INFO[Player.Title]$INFO[MusicPlayer.Artist,  ·  ,]', 'ui_26_semibold', W1, cond=play, scroll=True)
    o += lab(x + w - 32 - 240, y + 8, 240, 56, '$INFO[Player.Time]$INFO[Player.Duration, / ,]', 'num_22', W2, align='right', cond=play)
    o += ('<control type="progress"><left>%d</left><top>%d</top><width>%d</width><height>8</height>'
          '<texturebg colordiffuse="22ffffff">common/white.png</texturebg><midtexture colordiffuse="aeon_white">common/white.png</midtexture>'
          '<info>Player.Progress</info>%s</control>' % (x + 32, y + 84, w - 64, vis(play)))
    o += lab(x + 32, y + 100, w - 64, 30, '$VAR[PL_Container_NumItems_Item]$INFO[Container.TotalTime,  ·  ,]', 'cap_20', W3, cond=play)
    o += lab(x + 32, y, w - 64, 2 * R, '$VAR[PL_Container_NumItems_Item]$INFO[Container.TotalTime,  ·  ,]', 'ui_24', W2, cond='!' + play)
    return o


def pl_tile(x, y, s):
    has = '!String.IsEmpty(Container(50).ListItem.Icon)'
    return (img(x, y, s, s, 'x_deep') + art(x + 12, y + 12, s - 24, s - 24, '$INFO[Container(50).ListItem.Icon]', has, aspect='keep')
            + icon(x + (s - 64) // 2, y + (s - 64) // 2, 64, '$VAR[MS_PLGlyph]', 'ffffffff', '!' + has))


HEAD.append(M.variable('MS_PLGlyph', [('Window.IsActive(videoplaylist)', 'aeon/icons/film.png'), (None, 'aeon/icons/music.png')]))
HEAD.append(M.variable('MS_PLKick', [('Window.IsActive(videoplaylist)', '$INFO[Container(50).ListItem.Label2]'),
                                     (None, '$INFO[Container(50).ListItem.Artist]$INFO[Container(50).ListItem.Album,  ·  ,]')]))

PL = dict(kick='$LOCALIZE[2]', title='$VAR[Music_QueueTitle]', hkick='$VAR[MS_PLKick]',
          htitle='$INFO[Container(50).ListItem.Title]', pos='$INFO[Container(50).CurrentItem]$INFO[Container(50).NumItems, / ,]',
          tile=pl_tile, left=pl_left, body=pl_body, foot=pl_foot, one_body=True)


BODY = {'MPE': lambda st: frame(st, MPE), 'PLQ': lambda st: frame(st, PL)}


def write_includes():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- GENERATED by _src/msplaylist_0570.py: the playlist editor and the play queue in the Aeon menu styles.',
           '     Do not edit by hand; change the script and run it again. -->', '<includes>']
    out.extend(HEAD)
    for win, fn in BODY.items():
        for st in M.STYLES:
            out.append(M.include('MS_%s_%s' % (win, st), fn(st)))
    out.append('</includes>\n')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))


def patch():
    inc = os.path.join(X, 'Includes.xml')
    s = MM.rd(inc)
    if 'Includes_MenuStyles4.xml' not in s:
        a = '\t<include file="Includes_MenuStyles3.xml"/>\n'
        assert s.count(a) == 1
        s = s.replace(a, a + '\t<include file="Includes_MenuStyles4.xml"/>\n')
        MM.wr(inc, s)
    for f, old, name in (('MyMusicPlaylistEditor.xml', '<include condition="!$EXP[FGS]">MPE_Classic</include>', 'MPE'),
                         ('MyPlaylist.xml', '<include condition="!$EXP[FGS]">PL_Classic</include>', 'PLQ')):
        p = os.path.join(X, f)
        s = MM.rd(p)
        if 'MS_%s_' % name in s:
            continue
        assert s.count(old) == 1, f
        s = s.replace(old, old.replace('!$EXP[FGS]', '!$EXP[FGS] + !$EXP[Aeon_MS]') + MARK + '\n' + MM.ms_includes(name).rstrip('\n'))
        a = s.index('<include content="AG_TopBar">') + len('<include content="AG_TopBar">')
        s = s[:a] + '\n\t\t\t<param name="rule" value="!$EXP[Aeon_MS]"/>' + MARK + s[a:]
        MM.wr(p, s)


if __name__ == '__main__':
    write_includes()
    patch()
    print('ok', os.path.getsize(OUT))
