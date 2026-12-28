# -*- coding: utf-8 -*-
"""0.56.59 pvrmgr: the TV channel manager and the channel group manager in the Aeon menu styles (Mosaic / Ledger /
Bridge / Tab slab), on the same Settings-page frame as msmore_05659 (System information, Event log, ...). The user's
canvas notes (board 14, Aeon, 2026-11-29): "Has to be remade in Aeon styles" (both).
- Channel manager (DialogPVRChannelManager): its name in the title box; the channels (list 20) in the left
  column, number and name, dimmed when not active; the focused channel in the header (its client, its name, the
  position) with its logo as the tile; the body two columns: the channel's options (grouplist 9002: active, name, logo,
  guide, guide source, parental lock) and the other actions (9003: refresh logos, new channel, group manager,
  TV / radio); the foot the client line and OK / Apply now / Cancel as cells (9000).
- Group manager (DialogPVRGroupManager): the groups (list 13) left; the group in the header; the body the channels in
  the group (12) beside the ungrouped ones (11), each with Kodi's caption (22 / 21) and its count; the foot the
  actions as two rows of cells (9000: OK, add, rename, delete; 9001: hide, regenerate thumbnails, TV / radio).
Kodi's ids and control types as in the classic dialogs. Writes 1080i/Includes_MenuStyles3.xml and switches the two
windows (every other look keeps its page). Run from the skin folder after msmore_05659.py. Repeatable."""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ms_menus as M  # noqa: E402
import msmore_05659 as MM  # noqa: E402  (frame, rows; importing writes nothing)

R, BOX, W1, W2, W3 = M.R, M.BOX, M.W1, M.W2, M.W3
img, lab, icon, art, vis = M.img, M.lab, M.icon, M.art, M.vis
orow, glist, scrollbar, list_rows, ink, frame = MM.orow, MM.glist, MM.scrollbar, MM.list_rows, MM.ink, MM.frame
X = '1080i'
OUT = os.path.join(X, 'Includes_MenuStyles3.xml')
MARK = '<!-- 0.56.59 pvrmgr -->'


def cell(cid, w, label, ctype='button', extra=''):
    """a flush square cell (as M.cell_button) for any button type"""
    tex = ('<texturefocus colordiffuse="aeon_white">common/white.png</texturefocus>'
           '<texturenofocus colordiffuse="x_raised">common/white.png</texturenofocus>')
    if ctype == 'togglebutton':
        tex += ('<alttexturefocus colordiffuse="aeon_white">common/white.png</alttexturefocus>'
                '<alttexturenofocus colordiffuse="x_raised">common/white.png</alttexturenofocus>')
    if ctype == 'radiobutton':
        tex += MM.radio(w).replace('<radioposx>%d</radioposx>' % (w - 88), '<radioposx>%d</radioposx>' % (w - 76))
    al = '<align>left</align><textoffsetx>24</textoffsetx>' if ctype == 'radiobutton' else '<align>center</align>'
    return ('<control type="%s" id="%d"><width>%d</width><height>%d</height><font>ui_22_semibold</font>%s'
            '<aligny>center</aligny><textcolor>%s</textcolor><focusedcolor>aeon_onbar</focusedcolor><disabledcolor>55ffffff</disabledcolor>'
            '<selectedcolor>%s</selectedcolor><pulseonselect>false</pulseonselect>%s<label>%s</label>%s</control>'
            % (ctype, cid, w, R, al, W1, W1, tex, label, extra))


def hgroup(gid, x, y, w, nav, inner):
    return ('<control type="grouplist" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><itemgap>0</itemgap>'
            '<orientation>horizontal</orientation><align>right</align><usecontrolcoords>true</usecontrolcoords>%s%s</control>'
            % (gid, x, y, w, R, nav, inner))


FLAG = '[ListItem.Property(Changed) | ListItem.Property(ParentalLocked)]'


def chan_row(w, cid, numbered=True):
    def row(on, cond=None):
        if on is None:
            cond = None
        act = 'ListItem.Property(ActiveChannel)'
        name = '$INFO[ListItem.Property(Name)]' if numbered else '$INFO[ListItem.Label]'
        o = ''
        if numbered:
            o += lab(24, 0, 72, R, '$INFO[ListItem.Property(Number)]', 'num_22', ink(on, W3), cond=cond)
        x = 88
        if not numbered:
            o += art(24, 12, 48, 48, '$INFO[ListItem.Icon]', cond, aspect='keep')
        flags = lab(w - 24 - 120, 0, 120, R, '$VAR[Misc_ChannelMgrFlags]', 'cap_20', ink(on, BOX if not on else 'aeon_onbar'), align='right', cond=cond) if numbered else ''
        if not numbered:
            return o + lab(x, 0, w - x - 24, R, name, 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond=cond, scroll=bool(on))
        # 0.59.1: the name runs to the column's end; it stops at the flags (Changed / Locked) only on rows that have one
        for flag, nw in ((FLAG, w - x - 150), ('!' + FLAG, w - x - 14)):
            if on is None:
                o += lab(x, 0, nw, R, name, 'ui_24', W1, cond='%s + %s' % (act, flag))
                o += lab(x, 0, nw, R, name, 'ui_24', '44ffffff', cond='!%s + %s' % (act, flag))
            else:
                o += lab(x, 0, nw, R, name, 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond='%s + %s' % (cond, flag), scroll=bool(on))
        return o + flags
    return row


# --------------------------------------------------------------------------------------------- channel manager
def cm_left(x, y, w, rows):
    h = rows * R
    return ('<control type="list" id="20"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<onup>20</onup><ondown>20</ondown><onleft>noop</onleft><onright>9002</onright><pagecontrol>60</pagecontrol>'
            '<scrolltime tween="cubic" easing="out">200</scrolltime>%s</control>' % (x, y, w, h, list_rows(20, w, chan_row(w, 20)))
            + scrollbar(60, x + w, y, h, '<onleft>20</onleft><onright>9002</onright>'))


def cm_body(x, y, w, rows):
    c1 = w // 2
    c2 = w - c1
    opts = (orow(7, c1, '$LOCALIZE[19074]', 'radiobutton') + orow(8, c1, '$LOCALIZE[19201]', 'edit') + orow(9, c1, '$LOCALIZE[19202]') +
            orow(12, c1, '$LOCALIZE[19206]', 'radiobutton') + orow(13, c1, '$LOCALIZE[19200]', 'spincontrolex') +
            orow(14, c1, '$LOCALIZE[19267]', 'radiobutton'))
    misc = (orow(35, c2, '$LOCALIZE[19041]') + orow(31, c2, '$LOCALIZE[19204]') + orow(30, c2, '$LOCALIZE[19205]') +
            orow(34, c2, '$LOCALIZE[19024]', 'togglebutton',
                 '<altlabel>$LOCALIZE[19023]</altlabel><usealttexture>!String.IsEmpty(Window.Property(IsRadio))</usealttexture>'))
    o = img(x + c1, y, 1, rows * R, '22ffffff')
    o += glist(9002, x, y, c1, 6, '<onleft>20</onleft><onright>9003</onright><onup>9000</onup><ondown>9000</ondown>', opts)
    o += glist(9003, x + c1, y, c2, 4, '<onleft>9002</onleft><onright>noop</onright><onup>9000</onup><ondown>9000</ondown>', misc)
    return o


def cm_foot(x, y, w):
    o = lab(x + 32, y, w - 64, R, '$INFO[Container(20).ListItem.Property(ClientName),$LOCALIZE[19210]  ,]', 'ui_22', W2)
    o += hgroup(9000, x, y + R, w, '<onleft>20</onleft><onright>noop</onright><onup>9002</onup><ondown>9002</ondown>',
                M.cell_button(4, 240, '$LOCALIZE[186]') + M.cell_button(5, 300, '$LOCALIZE[14070]') + M.cell_button(6, 240, '$LOCALIZE[222]'))
    return o


def cm_tile(x, y, s):
    has = '!String.IsEmpty(Container(20).ListItem.Icon)'
    return (img(x, y, s, s, 'x_deep') + art(x + 20, y + 20, s - 40, s - 40, '$INFO[Container(20).ListItem.Icon]', has, aspect='keep')
            + icon(x + (s - 64) // 2, y + (s - 64) // 2, 64, 'aeon/icons/tv.png', 'ffffffff', '!' + has))


# 0.59.1: Kodi writes no heading in these two windows (the title box stood empty), so the title is the skin's; the
# channel column is 600 px in every style, which shows "NO| VIASAT SPORTS PREMIER LEAGUE 1 HD" (494 px) whole
CHMGR = dict(kick='$LOCALIZE[19019]', title='$LOCALIZE[19199]', tab_big='title', hkick='$INFO[Container(20).ListItem.Property(ClientName)]',
             htitle='$INFO[Container(20).ListItem.Property(Name)]', pos='$INFO[Container(20).CurrentItem]$INFO[Container(20).NumItems, / ,]',
             tile=cm_tile, left=cm_left, body=cm_body, foot=cm_foot, hscroll=True, half=True,
             wide=dict(mosaic=120, ledger=160, bridge=180, tabslab=200), grow=dict(tabslab=120))


# --------------------------------------------------------------------------------------------- group manager
def gm_left(x, y, w, rows):
    def row(on, cond=None):
        if on is None:
            cond = None
        return lab(32, 0, w - 64, R, '$INFO[ListItem.Label]', 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond=cond, scroll=bool(on))
    h = rows * R
    return ('<control type="list" id="13"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<onup>13</onup><ondown>13</ondown><onleft>noop</onleft><onright>12</onright><pagecontrol>73</pagecontrol>'
            '<scrolltime tween="cubic" easing="out">200</scrolltime>%s</control>' % (x, y, w, h, list_rows(13, w, row))
            + scrollbar(73, x + w, y, h, '<onleft>13</onleft><onright>12</onright>'))


def gm_body(x, y, w, rows):
    c1 = w // 2
    c2 = w - c1
    h = (rows - 1) * R
    o = img(x, y, w, R, '18000000') + img(x + c1, y, 1, rows * R, '22ffffff')
    # captions: Kodi writes 22 / 21; the counts beside them
    o += ('<control type="label" id="22"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><aligny>center</aligny>'
          '<font>cap_20</font><textcolor>%s</textcolor></control>' % (x + 32, y, c1 - 64 - 90, R, W3))
    o += lab(x + c1 - 32 - 90, y, 90, R, '$INFO[Container(12).NumItems]', 'cap_20', W3, align='right')
    o += ('<control type="label" id="21"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><aligny>center</aligny>'
          '<font>cap_20</font><textcolor>%s</textcolor></control>' % (x + c1 + 32, y, c2 - 64 - 90, R, W3))
    o += lab(x + w - 32 - 90, y, 90, R, '$INFO[Container(11).NumItems]', 'cap_20', W3, align='right')
    for cid, cx, cw, sb, left, right in ((12, x, c1, 72, 13, 11), (11, x + c1, c2, 71, 12, 9000)):
        o += ('<control type="list" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
              '<onup>%d</onup><ondown>%d</ondown><onleft>%d</onleft><onright>%d</onright><pagecontrol>%d</pagecontrol>'
              '<scrolltime tween="cubic" easing="out">200</scrolltime>%s</control>'
              % (cid, cx, y + R, cw, h, cid, cid, left, right, sb, list_rows(cid, cw, chan_row(cw, cid, numbered=False))))
        o += scrollbar(sb, cx + cw, y + R, h, '<onleft>%d</onleft><onright>%d</onright>' % (cid, right))
    o += '<control type="label" id="20"><left>0</left><top>0</top><width>1</width><height>1</height><visible>false</visible></control>'
    return o


def gm_foot(x, y, w):
    nav1 = '<onleft>11</onleft><onright>noop</onright><onup>12</onup><ondown>9001</ondown>'
    nav2 = '<onleft>11</onleft><onright>noop</onright><onup>9000</onup><ondown>12</ondown>'
    row1 = (cell(26, 220, '$LOCALIZE[31211]') + cell(27, 220, '$LOCALIZE[31212]') + cell(28, 220, '$LOCALIZE[31213]') + cell(29, 200, '$LOCALIZE[186]'))
    row2 = (cell(25, 260, '$LOCALIZE[19289]', 'radiobutton') + cell(35, 340, '$LOCALIZE[13315]') +
            cell(34, 260, '$LOCALIZE[19174]', 'togglebutton', '<altlabel>$LOCALIZE[19173]</altlabel>'))
    return hgroup(9000, x, y, w, nav1, row1) + hgroup(9001, x, y + R, w, nav2, row2)


def gm_tile(x, y, s):
    return MM.tile_glyph(x, y, s, 'aeon/icons/stack.png')


GRPMGR = dict(kick='$LOCALIZE[19019]', title='$LOCALIZE[19048]', tab_big='title', hkick='$INFO[Container(13).ListItem.Property(ClientName)]',
              htitle='$INFO[Container(13).ListItem.Label]', pos='$INFO[Container(13).CurrentItem]$INFO[Container(13).NumItems, / ,]',
              tile=gm_tile, left=gm_left, body=gm_body, foot=gm_foot, half=True)


def page(P):
    def f(st):
        h = MM.HEIGHT[st]
        return M.DIM + frame(st, P, (1080 - h) // 2)
    return f


BODY = {'PVRChMgr': page(CHMGR), 'PVRGrpMgr': page(GRPMGR)}


def write_includes():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- GENERATED by _src/pvrmgr_05659.py: the TV channel manager and the channel group manager in the Aeon menu styles.',
           '     Do not edit by hand; change the script and run it again. -->', '<includes>']
    for win, fn in BODY.items():
        for st in M.STYLES:
            out.append(M.include('MS_%s_%s' % (win, st), fn(st)))
    out.append('</includes>\n')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))


def patch():
    inc = os.path.join(X, 'Includes.xml')
    s = MM.rd(inc)
    if 'Includes_MenuStyles3.xml' not in s:
        a = '\t<include file="Includes_MenuStyles2.xml"/>\n'
        assert s.count(a) == 1
        s = s.replace(a, a + '\t<include file="Includes_MenuStyles3.xml"/>\n')
        MM.wr(inc, s)
    for f, name in (('DialogPVRChannelManager.xml', 'PVRChMgr'), ('DialogPVRGroupManager.xml', 'PVRGrpMgr')):
        p = os.path.join(X, f)
        s = MM.rd(p)
        if 'MS_%s_' % name in s:
            continue
        old = '<include condition="!$EXP[FGS]">%s_PageClassic</include>' % name
        assert s.count(old) == 1, f
        s = s.replace(old, '<include condition="!$EXP[FGS] + !$EXP[Aeon_MS]">%s_PageClassic</include>%s\n' % (name, MARK)
                      + MM.ms_includes(name).rstrip('\n'))
        s = s.replace('\t<include>Anim_DialogOpenClose</include>', '\t<include condition="!$EXP[Aeon_MS]">Anim_DialogOpenClose</include>')
        MM.wr(p, s)


if __name__ == '__main__':
    write_includes()
    patch()
    print('ok', os.path.getsize(OUT))
