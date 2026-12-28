# -*- coding: utf-8 -*-
"""0.56.59 msmore: System information, Event log, Profiles and the Smart playlist editor in the Aeon menu styles
(Mosaic / Ledger / Bridge / Tab slab). The user's canvas notes (board 11, Aeon column, 2026-11-27): "have to be remade
in Aeon styles, e.g. bridge, ledger etc."; the smart playlist "is too one-dimensional".

Every window gets the style's own Settings-page frame (the same boxes, steps and tiles as MS_SetCat_<style>):
the title box, the left column of rows, the header box over the body (kicker, title, position), the joining art tile,
the body box and a foot band. Kodi's ids stay as in the classic windows.
- System information: the sections left, Kodi's info lines in the body, the build lines and the memory / CPU meters in
  the foot; the tile is the open section's glyph.
- Event log: the options left, one event per row in the body (icon, name, time), the focused event in the header and
  its description in the foot; the tile is the event's icon.
- Profiles: login screen / auto login left, the profiles in the body, the focused profile's picture as the tile.
- Smart playlist editor: Kodi's heading in the title box, the options (name + value) left, the rules in the body, the
  hint and OK / Cancel in the foot.
Writes 1080i/Includes_MenuStyles2.xml (its own file, so ms_menus.py and its later patches stay untouched), registers it
in Includes.xml, and switches the four windows (the classic bodies stay for every other look). Repeatable.
Run from the skin folder: python _src/msmore_05659.py"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ms_menus as M  # noqa: E402  (helpers and palette; importing does not write anything)

R, BOX, W1, W2, W3, CAP = M.R, M.BOX, M.W1, M.W2, M.W3, M.CAP_ON_BOX
img, lab, icon, art, vis, esc, textbox = M.img, M.lab, M.icon, M.art, M.vis, M.esc, M.textbox
SY0 = M.SY0
X = os.path.join('1080i')
OUT = os.path.join(X, 'Includes_MenuStyles2.xml')
STYLES = M.STYLES
HEIGHT = {'mosaic': 13 * R, 'ledger': 13 * R, 'bridge': 13 * R, 'tabslab': 12 * R + 24}
ROWLINE = '<texture border="24,0,24,0" colordiffuse="16ffffff">aeon/ms/rowline.png</texture>'
SB = ('<texturesliderbackground colordiffuse="10ffffff">common/white.png</texturesliderbackground>'
      '<texturesliderbar colordiffuse="44ffffff">common/white.png</texturesliderbar>'
      '<texturesliderbarfocus colordiffuse="aeon_white">common/white.png</texturesliderbarfocus>'
      '<orientation>vertical</orientation><showonepage>false</showonepage>')


# ---------------------------------------------------------------------------------------------------------------
# rows
def radio(w):
    return ('<radiowidth>56</radiowidth><radioheight>32</radioheight><radioposx>%d</radioposx>'
            '<textureradioonfocus colordiffuse="aeon_onbar">aeon/ms/radio_on.png</textureradioonfocus>'
            '<textureradioonnofocus colordiffuse="$VAR[Aeon_BoxAccent]">aeon/ms/radio_on.png</textureradioonnofocus>'
            '<textureradioofffocus colordiffuse="aeon_onbar">aeon/ms/radio_off.png</textureradioofffocus>'
            '<textureradiooffnofocus colordiffuse="88ffffff">aeon/ms/radio_off.png</textureradiooffnofocus>' % (w - 88))


def orow(cid, w, label='', ctype='button', extra=''):
    """a menu row: 72 high, the white bar with aeon_onbar ink, a hairline otherwise; Kodi writes values as label2"""
    tex = ('<texturefocus colordiffuse="aeon_white">common/white.png</texturefocus>'
           '<texturenofocus border="24,0,24,0" colordiffuse="16ffffff">aeon/ms/rowline.png</texturenofocus>')
    if ctype == 'togglebutton':
        tex += ('<alttexturefocus colordiffuse="aeon_white">common/white.png</alttexturefocus>'
                '<alttexturenofocus border="24,0,24,0" colordiffuse="16ffffff">aeon/ms/rowline.png</alttexturenofocus>')
    if ctype == 'radiobutton':
        tex += radio(w)
    return ('<control type="%s" id="%d"><width>%d</width><height>%d</height><font>ui_24</font><textcolor>%s</textcolor>'
            '<focusedcolor>aeon_onbar</focusedcolor><disabledcolor>44ffffff</disabledcolor><selectedcolor>%s</selectedcolor>'
            '<textoffsetx>32</textoffsetx><aligny>center</aligny><pulseonselect>false</pulseonselect>%s%s%s</control>'
            % (ctype, cid, w, R, W1, W1, tex, '<label>%s</label>' % label if label else '', extra))


def glist(cid, x, y, w, rows, nav, inner):
    return ('<control type="grouplist" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><itemgap>0</itemgap>'
            '<orientation>vertical</orientation><usecontrolcoords>true</usecontrolcoords>%s%s</control>' % (cid, x, y, w, rows * R, nav, inner))


def scrollbar(cid, x, y, h, nav, cond=None):
    return ('<control type="scrollbar" id="%d"><left>%d</left><top>%d</top><width>4</width><height>%d</height>%s%s%s</control>'
            % (cid, x - 4, y, h, SB, nav, vis(cond)))


def list_rows(cid, w, fn):
    """item / focused layouts of a 72 px list: fn(focused, ink, font) draws the row's content"""
    fc = 'Control.HasFocus(%d)' % cid
    line = '<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>%s%%s</control>' % (w, R, ROWLINE)
    item = line % '' + fn(None)
    foc = (line % vis('!' + fc) + img(0, 0, w, R, 'aeon_white', fc) + fn(False, '!' + fc) + fn(True, fc))
    return ('<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s</focusedlayout>'
            % (w, R, item, w, R, foc))


def ink(on, normal):
    return 'aeon_onbar' if on else normal


def tile_glyph(x, y, s, glyph, color='x_deep'):
    return img(x, y, s, s, color) + icon(x + (s - 64) // 2, y + (s - 64) // 2, 64, glyph, 'ffffffff')


# ---------------------------------------------------------------------------------------------------------------
# the frame: the style's Settings page
def frame(st, P, y0=SY0):
    """P: kick, title (or heading=id: Kodi's heading label), hkick, htitle, pos, tile(x, y, s), left(x, y, w, rows),
    body(x, y, w, rows), foot(x, y, w) or None, wrap(controls) (optional), tab_big ('title' puts the title in the slab)
    0.59.1: wide (px moved from the body to the left column) and grow (px the body gets back, the page wider) are a
    number or {style: number}; hscroll lets a long header title scroll; half puts Ledger's seam at the body's middle"""
    bg, ctl = [], []
    wide, grow = (v.get(st, 0) if isinstance(v, dict) else v for v in (P.get('wide', 0), P.get('grow', 0)))
    foot = P.get('foot')

    def title(x, y, w, h=64, font='font37'):
        if P.get('heading'):
            return M.heading(x, y, w, h, font, cid=P['heading'])
        return lab(x, y, w, h, P['title'], font, 'ffffffff', scroll=True)

    def tbox(x, y, w, color, room=0):
        return (img(x, y, w, 2 * R, color) + lab(x + 32, y + 22, w - 64 - room, 30, '[UPPERCASE]%s[/UPPERCASE]' % P['kick'], 'cap_20', CAP)
                + title(x + 32, y + 52, w - 64 - room))

    def header(x, y, w, kc=W3, with_pos=True):
        o = lab(x + 32, y + 22, w - 64 - (220 if with_pos else 0), 30, P['hkick'], 'cap_20', kc)
        if with_pos and P.get('pos'):
            o += lab(x + w - 32 - 200, y + 22, 200, 30, P['pos'], 'cap_20', kc, align='right')
        return o + lab(x + 32, y + 52, w - 64, 64, P['htitle'], 'font37', 'ffffffff', scroll=bool(P.get('hscroll')))

    if st in ('mosaic', 'ledger', 'bridge'):
        CW, OW = {'mosaic': (480, 900), 'ledger': (440, 1000), 'bridge': (420, 960)}[st]
        CW, OW = CW + wide, OW - wide + grow
        x0, ly = (1920 - CW - OW) // 2, y0 + 2 * R
        if st == 'mosaic':
            # the tile stands at the right end of the title box, the header runs over the whole body
            bg.append(tbox(x0, y0, CW, BOX, room=2 * R - 8))
            bg.append(img(x0 + CW, y0, OW, 2 * R, 'x_deep') + header(x0 + CW, y0, OW))
            bg.append(P['tile'](x0 + CW - 2 * R, y0, 2 * R))
            by, brows = ly, 9
        elif st == 'ledger':
            # the header box stops at the tile; the body is the label column and the value column
            bg.append(tbox(x0, y0, CW, BOX))
            bg.append(img(x0 + CW, y0, OW - 2 * R, 2 * R, 'x_deep') + header(x0 + CW, y0, OW - 2 * R))
            bg.append(P['tile'](x0 + CW + OW - 2 * R, y0, 2 * R))
            by, brows = ly, 9
        else:
            # the step: the position on the title box's first row, the header one row lower, the tile above its end
            ox = x0 + CW
            bg.append(tbox(x0, y0, CW, BOX))
            if P.get('pos'):
                bg.append(img(ox, y0, 240, R, 'x_raised') + lab(ox + 28, y0, 200, R, P['pos'], 'num_22', W2))
            bg.append(img(ox, y0 + R, OW - 2 * R, 2 * R, 'x_deep') + header(ox, y0 + R, OW - 2 * R, with_pos=False))
            bg.append(P['tile'](ox + OW - 2 * R, y0, 2 * R) + img(ox + OW - 2 * R, y0 + 2 * R, 2 * R, R, 'x_deep'))
            by, brows = y0 + 3 * R, 8
        bx = x0 + CW
        bg.append(img(x0, ly, CW, 11 * R, 'x_panel'))
        ctl.append(P['left'](x0, ly, CW, 11))
        if not foot:
            brows += 2
        if st == 'ledger' and not P.get('one_body'):     # one_body (0.57.0): a list body in one colour, no column seam
            seam = OW // 2 if P.get('half') else 560
            bg.append(img(bx, by, seam, brows * R, 'x_raised') + img(bx + seam, by, OW - seam, brows * R, 'x_panel'))
        else:
            bg.append(img(bx, by, OW, brows * R, 'x_raised'))
        ctl.append(P['body'](bx, by, OW, brows))
        if foot:
            bg.append(img(bx, by + brows * R, OW, 2 * R, 'x_deep'))
            ctl.append(foot(bx, by + brows * R, OW))
    else:
        # Tab slab: the rows are the tabs; the slab in the palette colour carries the header, the body and the foot 24 px in
        TW, SW = 400 + wide, 960 - wide + grow
        x0 = (1920 - TW - SW - 2 * R) // 2
        sx = x0 + TW
        bg.append(img(x0, y0, TW, 11 * R, 'x_raised'))
        ctl.append(P['left'](x0, y0, TW, 11))
        bg.append(img(sx, y0, SW, 12 * R + 24, BOX))
        # the header's kicker joins the slab's; an info that can be empty brings its own separator
        hk = P.get('tab_hkick', P['hkick'])
        if hk.startswith('$INFO[') and hk.endswith(']') and ',' not in hk:
            hk = hk[:-1] + ', · ,]'
        elif hk and not hk.startswith('$INFO['):
            hk = ' · ' + hk
        kick = P['kick'] + hk
        bg.append(lab(sx + 32, y0 + 14, SW - 64 - 220, 26, '[UPPERCASE]%s[/UPPERCASE]' % kick, 'cap_20', CAP))
        if P.get('pos'):
            bg.append(lab(sx + SW - 32 - 200, y0 + 14, 200, 26, P['pos'], 'cap_20', CAP, align='right'))
        bg.append(title(sx + 32, y0 + 40, SW - 64) if P.get('tab_big') == 'title' else lab(sx + 32, y0 + 40, SW - 64, 64, P['htitle'], 'font37', 'ffffffff'))
        bg.append(P['tile'](sx + SW, y0, 2 * R))
        brows = 8 if foot else 10
        bg.append(img(sx + 24, y0 + 2 * R, SW - 48, brows * R, 'x_panel'))
        ctl.append(P['body'](sx + 24, y0 + 2 * R, SW - 48, brows))
        if foot:
            bg.append(img(sx + 24, y0 + 10 * R, SW - 48, 2 * R, 'x_deep'))
            ctl.append(foot(sx + 24, y0 + 10 * R, SW - 48))
    controls = ''.join(ctl)
    if P.get('wrap'):
        controls = P['wrap'](controls)
    return ''.join(bg) + controls


# ---------------------------------------------------------------------------------------------------------------
# System information (SettingsSystemInfo, window 10007)
SECS = [(95, 20037, 'info'), (94, 13277, 'disc'), (96, 13279, 'cloud'), (97, 13280, 'film'), (98, 13281, 'ram'),
        (99, 19191, 'tv'), (100, 12389, 'lock'), (101, 12396, 'star')]
SYS_PROP = 'Window.Property(aeon.sysinfo)'
HEAD = [M.variable('MS_SysIcon', [('String.IsEqual(%s,%d)' % (SYS_PROP, i), 'aeon/icons/%s.png' % g) for i, _, g in SECS[1:]]
                   + [('', 'aeon/icons/info.png')]),
        M.variable('MS_SysPos', [('String.IsEqual(%s,%d)' % (SYS_PROP, i), '%d / %d' % (n + 1, len(SECS))) for n, (i, _, _) in enumerate(SECS[1:], 1)]
                   + [('', '1 / %d' % len(SECS))])]
SYS_LINE = 48                   # 12 lines in 8 rows (576 px)
SYS_HIDE = '!Control.IsVisible(30) + !Control.IsVisible(102)'


def sys_left(x, y, w, rows):
    o = ''.join(img(x, y + n * R, w, R, '28ffffff', '!ControlGroup(9000).HasFocus + String.IsEqual(%s,%d)' % (SYS_PROP, i))
                for n, (i, _, _) in enumerate(SECS))
    rows_xml = ''.join(orow(i, w, '$LOCALIZE[%d]' % s, extra='<onfocus>SetProperty(aeon.sysinfo,%d)</onfocus>' % i) for i, s, _ in SECS)
    return o + glist(9000, x, y, w, len(SECS), '<onup>9000</onup><ondown>9000</ondown><onleft>noop</onleft><onright>60</onright>', rows_xml)


def sys_body(x, y, w, rows):
    h = rows * R
    o = ''.join(img(x, y + (n + 1) * SYS_LINE - 1, w, 1, '16ffffff', '!String.IsEmpty(Control.GetLabel(%d)) + %s' % (n + 2, SYS_HIDE))
                for n in range(12))
    lines = ''.join('<control type="label" id="%d"><width>%d</width><height>%d</height><aligny>center</aligny><font>ui_24</font>'
                    '<textcolor>%s</textcolor></control>' % (n + 2, w - 64, SYS_LINE, W1) for n in range(12))
    o += ('<control type="grouplist"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><itemgap>0</itemgap>'
          '<orientation>vertical</orientation>%s</control>' % (x + 32, y, w - 64, 12 * SYS_LINE, lines))
    th = (h - 32) // M.PLOT_LINE * M.PLOT_LINE
    o += ('<control type="textbox" id="30"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><font>body_24</font>'
          '<textcolor>%s</textcolor><pagecontrol>60</pagecontrol><autoscroll delay="5000" repeat="7500" time="5000">!Control.HasFocus(60)</autoscroll></control>'
          % (x + 32, y + 16, w - 80, th, W1))
    o += scrollbar(60, x + w, y, h, '<onleft>9000</onleft><onright>9000</onright>', 'Control.IsVisible(30)')
    q = min(360, h - 216)
    o += ('<control type="group" id="102"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s'
          '<control type="multiimage" id="103"><left>0</left><top>124</top><width>%d</width><height>%d</height>'
          '<imagepath>special://xbmc/media/qr/kodilove/</imagepath><aspectratio align="left">keep</aspectratio>'
          '<timeperimage>5000</timeperimage><fadetime>600</fadetime><randomize>false</randomize></control>%s</control>'
          % (x + 32, y + 16, w - 64, h - 32, textbox(0, 0, w - 64, 3 * M.PLOT_LINE, '$LOCALIZE[12397]', 'body_24', W1),
             q, q, lab(0, 136 + q, w - 64, 40, '$LOCALIZE[12398]', 'ui_22', W3)))
    return o


def meter(x, y, w, text, info, cond=None):
    return (lab(x, y, w, 30, text, 'ui_22', W2, cond=cond) +
            '<control type="progress"><left>%d</left><top>%d</top><width>%d</width><height>8</height>'
            '<texturebg colordiffuse="22ffffff">common/white.png</texturebg><midtexture colordiffuse="aeon_white">common/white.png</midtexture>'
            '<info>%s</info>%s</control>' % (x, y + 36, w, info, vis(cond)))


def sys_foot(x, y, w):
    lw = w * 11 // 20
    o = ('<control type="grouplist"><left>%d</left><top>%d</top><width>%d</width><height>120</height><itemgap>0</itemgap>'
         '<orientation>vertical</orientation>%s%s<control type="label" id="53"><width>%d</width><height>40</height><font>ui_22</font>'
         '<textcolor>%s</textcolor></control></control>'
         % (x + 32, y + 12, lw - 32, lab(0, 0, lw - 32, 40, 'Kodi $INFO[System.BuildVersionShort]$INFO[System.BuildVersionCode,  (,)]', 'ui_22', W1),
            lab(0, 0, lw - 32, 40, '$INFO[System.BuildVersionGit,Git  ,]', 'ui_22', W3), lw - 32, W3))
    o = o.replace('<control type="label"><left>0</left><top>0</top>', '<control type="label">')
    mx, mw = x + lw + 16, w - lw - 48
    o += meter(mx, y + 22, mw, '$LOCALIZE[31809]  $INFO[System.Memory(used.percent)]', 'System.Memory(used)')
    o += meter(mx, y + 80, mw, 'CPU  $INFO[System.CPUUsage]', 'System.CPUUsage', 'System.SupportsCPUUsage')
    return o


SYSINFO = dict(kick='$LOCALIZE[5]', title='$LOCALIZE[130]', hkick='$INFO[System.FriendlyName]', htitle='$VAR[Aeon_SysInfoSection]', pos='$VAR[MS_SysPos]',
               tile=lambda x, y, s: tile_glyph(x, y, s, '$VAR[MS_SysIcon]'), left=sys_left, body=sys_body, foot=sys_foot)


# ---------------------------------------------------------------------------------------------------------------
# Event log (EventLog): group 9100 holds the list 50 and the options 9000, so an empty log still lands on the options
def ev_left(x, y, w, rows):
    rows_xml = (orow(4, w, '$LOCALIZE[31223] $LOCALIZE[584]', 'togglebutton', '<altlabel>$LOCALIZE[31223] $LOCALIZE[585]</altlabel>')
                + orow(21, w) + orow(22, w, ctype='radiobutton') + orow(20, w, '$LOCALIZE[192]')
                + orow(501, w, '$LOCALIZE[5]', extra='<onclick>ActivateWindow(systemsettings,logging)</onclick>'))
    return glist(9000, x, y, w, 5, '<onup>9000</onup><ondown>9000</ondown><onleft>noop</onleft><onright>50</onright><onback>50</onback>', rows_xml)


def ev_body(x, y, w, rows):
    def row(on, cond=None):
        if on is None:
            cond = None
        return (icon(24, 16, 40, '$INFO[ListItem.Icon]', 'ffffffff', cond) +
                lab(88, 0, w - 88 - 300, R, '$INFO[ListItem.Label]', 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond=cond, scroll=bool(on)) +
                lab(w - 32 - 260, 0, 260, R, '$INFO[ListItem.Label2]', 'ui_22', ink(on, W2), align='right', cond=cond))
    h = rows * R
    o = ('<control type="list" id="50"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
         '<onup>50</onup><ondown>50</ondown><onleft>9000</onleft><onright>60</onright><pagecontrol>60</pagecontrol>'
         '<scrolltime tween="cubic" easing="out">200</scrolltime><viewtype label="535">list</viewtype>%s</control>'
         % (x, y, w, h, list_rows(50, w, row)))
    o += scrollbar(60, x + w, y, h, '<onleft>50</onleft><onright>9000</onright>')
    o += lab(x + 32, y, w - 64, R, '$LOCALIZE[31224]', 'ui_24', W2, cond='Integer.IsEqual(Container(50).NumItems,0) + !Container.IsUpdating')
    return o


def ev_foot(x, y, w):
    return textbox(x + 32, y + 18, w - 64, 3 * M.PLOT_LINE, '$INFO[Container(50).ListItem.Property(Event.Description)]', 'body_24', W2)


def ev_tile(x, y, s):
    return (img(x, y, s, s, 'x_deep') + icon(x + 24, y + 24, s - 48, '$INFO[Container(50).ListItem.Icon]', 'ffffffff',
                                              'Integer.IsGreater(Container(50).NumItems,0)')
            + icon(x + (s - 64) // 2, y + (s - 64) // 2, 64, 'aeon/icons/lines.png', 'ffffffff', 'Integer.IsEqual(Container(50).NumItems,0)'))


EVENTLOG = dict(kick='$LOCALIZE[5]', title='$LOCALIZE[31264]', hkick='$INFO[Container(50).ListItem.Label2]',
                htitle='$INFO[Container(50).ListItem.Label]', pos='$INFO[Container(50).CurrentItem]$INFO[Container(50).NumItems, / ,]',
                tile=ev_tile, left=ev_left, body=ev_body, foot=ev_foot,
                wrap=lambda c: '<control type="group" id="9100"><defaultcontrol always="true">50</defaultcontrol>%s</control>' % c)


# ---------------------------------------------------------------------------------------------------------------
# Profiles (SettingsProfile): list 2, login screen 4, auto login 5
def prof_left(x, y, w, rows):
    rows_xml = (orow(4, w, '$LOCALIZE[31270]', 'radiobutton') +
                orow(5, w, '$LOCALIZE[31271]', extra='<label2>$INFO[System.ProfileAutoLogin]</label2>'
                     '<enable>!Window.IsVisible(ProfileSettings) + !System.HasLoginScreen</enable>'))
    return glist(9001, x, y, w, 2, '<onup>9001</onup><ondown>9001</ondown><onleft>noop</onleft><onright>2</onright>', rows_xml)


def prof_body(x, y, w, rows):
    def row(on, cond=None):
        if on is None:
            cond = None
        o = '' if on is not None else pic(False)
        return o + (lab(104, 0, w - 104 - 320, R, '$INFO[ListItem.Label]', 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond=cond) +
                    lab(w - 32 - 280, 0, 280, R, '$INFO[ListItem.Label2]', 'ui_22', ink(on, W2), align='right', cond=cond))

    def row2(on, cond=None):
        # the picture once in the focused layout, over the bar
        return row(on, cond) + (pic(True) if on else '')

    def pic(on):
        # no picture: the person glyph in a deep box (on the bar: the glyph in bar ink, no box)
        e = 'String.IsEmpty(ListItem.Icon)'
        return ((img(24, 8, 56, 56, 'x_deep', e) if not on else '') + icon(36, 20, 32, 'aeon/icons/artist.png', 'aeon_onbar' if on else W2, e)
                + art(24, 8, 56, 56, '$INFO[ListItem.Icon]'))
    return ('<control type="list" id="2"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<onup>2</onup><ondown>2</ondown><onleft>9001</onleft><onright>noop</onright>'
            '<scrolltime tween="cubic" easing="out">200</scrolltime>%s</control>' % (x, y, w, rows * R, list_rows(2, w, row2)))


def prof_tile(x, y, s):
    has = '!String.IsEmpty(Container(2).ListItem.Icon)'
    return (img(x, y, s, s, 'x_deep') + art(x, y, s, s, '$INFO[Container(2).ListItem.Icon]', has) +
            icon(x + (s - 64) // 2, y + (s - 64) // 2, 64, 'aeon/icons/artist.png', 'ffffffff', '!' + has))


PROFILES = dict(kick='$LOCALIZE[5]', title='$LOCALIZE[13200]', hkick='$INFO[Container(2).ListItem.Label2,$LOCALIZE[31881]  ,]',
                tab_hkick='$INFO[Container(2).ListItem.Label2, · $LOCALIZE[31881]  ,]',
                htitle='$INFO[Container(2).ListItem.Label]', pos='$INFO[Container(2).CurrentItem]$INFO[Container(2).NumItems, / ,]',
                tile=prof_tile, left=prof_left, body=prof_body, foot=None)


# ---------------------------------------------------------------------------------------------------------------
# Smart playlist editor (SmartPlaylistEditor dialog): heading 2, options 500, rules 10, OK 20 / Cancel 21 in 9001
SPE_ROWS = [(22, '$LOCALIZE[467]'), (12, '$LOCALIZE[21433]'), (1101, None), (16, '$LOCALIZE[21424]'), (17, '$LOCALIZE[21427]'),
            (18, '$LOCALIZE[21429]'), (19, '$LOCALIZE[31273]'), (23, '$LOCALIZE[21458]'), (24, '$LOCALIZE[467]: $LOCALIZE[21459]')]


def spe_left(x, y, w, rows):
    out = ''
    for cid, label in SPE_ROWS:
        if label is None:
            out += ('<control type="label" id="1101"><width>%d</width><height>%d</height><textoffsetx>32</textoffsetx><aligny>center</aligny>'
                    '<font>cap_20</font><textcolor>%s</textcolor><label>[UPPERCASE]$LOCALIZE[31272][/UPPERCASE]</label></control>' % (w, R, W3))
        else:
            out += orow(cid, w, label, 'radiobutton' if cid == 24 else 'button')
    return glist(500, x, y, w, len(SPE_ROWS), '<onup>500</onup><ondown>500</ondown><onleft>9001</onleft><onright>10</onright>', out)


def spe_body(x, y, w, rows):
    def row(on, cond=None):
        if on is None:
            cond = None
        return lab(32, 0, w - 64, R, '$INFO[ListItem.Label]', 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond=cond, scroll=bool(on))
    return ('<control type="list" id="10"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<onup>10</onup><ondown>9001</ondown><onleft>500</onleft><onright>9001</onright>'
            '<scrolltime tween="cubic" easing="out">200</scrolltime><orientation>vertical</orientation>%s</control>'
            % (x, y, w, rows * R, list_rows(10, w, row)))


def spe_foot(x, y, w):
    o = lab(x + 32, y, w - 64, R, '$LOCALIZE[31274]', 'ui_22', W2)
    o += ('<control type="grouplist" id="9001"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><itemgap>0</itemgap>'
          '<orientation>horizontal</orientation><align>right</align><usecontrolcoords>true</usecontrolcoords>'
          '<onleft>500</onleft><onright>noop</onright><onup>10</onup><ondown>10</ondown>%s%s</control>'
          % (x, y + R, w, R, M.cell_button(20, 240, '$LOCALIZE[186]'), M.cell_button(21, 240, '$LOCALIZE[222]')))
    return o


SPE = dict(kick='$LOCALIZE[136]', heading=2, hkick='', htitle='$LOCALIZE[31793]', tab_big='title',
           pos='$INFO[Container(10).CurrentItem]$INFO[Container(10).NumItems, / ,]', tile=lambda x, y, s: tile_glyph(x, y, s, 'aeon/icons/stack.png'),
           left=spe_left, body=spe_body, foot=spe_foot, wide=120)


def spe(st):
    h = HEIGHT[st]
    return M.DIM + frame(st, SPE, (1080 - h) // 2)


# ---------------------------------------------------------------------------------------------------------------
# Text viewer (DialogTextViewer): heading 1, textbox 5, scrollbar 3000, the hidden focus button 1000 (Up / Down page,
# OK closes). Canvas note 2026-11-28 on the Aeon text viewer: "very one-dimensional. not really using Aeons color
# palette". The left column shows what the text belongs to (the item underneath: an add-on's icon, name, version).
TV_ADDON = '[Window.IsVisible(addoninformation) | Window.IsVisible(addonbrowser)]'
TV_HAS = TV_ADDON + ' + !String.IsEmpty(ListItem.Icon)'


def tv_left(x, y, w, rows):
    s = min(w - 64, 4 * R)
    o = (img(x + 32, y + 32, s, s, 'x_deep', '![%s]' % TV_HAS) +
         icon(x + 32 + (s - 64) // 2, y + 32 + (s - 64) // 2, 64, 'aeon/icons/lines.png', W2, '![%s]' % TV_HAS) +
         art(x + 32, y + 32, s, s, '$INFO[ListItem.Icon]', TV_HAS, aspect='keep'))
    o += lab(x + 32, y + 48 + s, w - 64, 44, '$INFO[ListItem.Label]', 'ui_30_semibold', W1, scroll=True, cond=TV_ADDON)
    o += lab(x + 32, y + 92 + s, w - 64, 36, '$INFO[ListItem.AddonVersion]', 'ui_22', W2, cond=TV_ADDON)
    o += lab(x + 32, y + 128 + s, w - 64, 36, '$INFO[ListItem.AddonCreator]', 'ui_22', W3, cond=TV_ADDON)
    return o + ('<control type="button" id="1000"><include>AG_Hidden</include><onclick>Action(Close)</onclick>'
                '<onup>PageUp(3000)</onup><ondown>PageDown(3000)</ondown><onleft>noop</onleft><onright>noop</onright></control>')


def tv_body(x, y, w, rows):
    h = rows * R
    th = (h - 32) // M.PLOT_LINE * M.PLOT_LINE
    return ('<control type="textbox" id="5"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><font>body_24</font>'
            '<monofont>Mono26</monofont><textcolor>%s</textcolor><pagecontrol>3000</pagecontrol></control>' % (x + 32, y + 16, w - 80, th, W1)
            + scrollbar(3000, x + w, y, h, '<onup>3000</onup><ondown>3000</ondown><onleft>1000</onleft><onright>1000</onright>'))


TEXTVIEW = dict(kick='Kodi', heading=1, hkick='$LOCALIZE[31014]', htitle='$INFO[Container(5).CurrentPage]$INFO[Container(5).NumPages, / ,]',
                tab_big='title', pos='', tile=lambda x, y, s: tile_glyph(x, y, s, 'aeon/icons/lines.png'),
                left=tv_left, body=tv_body, foot=None)


def textview(st):
    return M.DIM + frame(st, TEXTVIEW, (1080 - HEIGHT[st]) // 2)


# ---------------------------------------------------------------------------------------------------------------
# Folder browser (FileBrowser): heading 411, list 450, path 412, OK 413 / Cancel 414 / New folder 415 / Mirror 416 in
# 9000, scrollbar 60. Same canvas note. The buttons are the left column's rows, the folders the body, the path the foot.
def fb_left(x, y, w, rows):
    out = (orow(413, w, '$LOCALIZE[186]') + orow(414, w, '$LOCALIZE[222]') +
           orow(415, w, '$LOCALIZE[119]', extra='<visible>Control.IsEnabled(415)</visible>') +
           orow(416, w, '$LOCALIZE[749]', extra='<visible>Control.IsEnabled(416)</visible>'))
    return glist(9000, x, y, w, 4, '<onup>9000</onup><ondown>9000</ondown><onleft>noop</onleft><onright>450</onright>', out)


def fb_body(x, y, w, rows):
    def row(on, cond=None):
        if on is None:
            cond = None
        # no row icons: the skin has no default folder pictures (Kodi's DefaultFolder*.png draw nothing)
        return (lab(32, 0, w - 32 - 220, R, '$INFO[ListItem.Label]', 'ui_24_semibold' if on else 'ui_24', ink(on, W1), cond=cond, scroll=bool(on)) +
                lab(w - 32 - 180, 0, 180, R, '$INFO[ListItem.Label2]', 'ui_22', ink(on, W2), align='right', cond=cond))
    h = rows * R
    return ('<control type="list" id="450"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<onup>450</onup><ondown>450</ondown><onleft>9000</onleft>'
            '<onright condition="Container(450).HasNext | Container(450).HasPrevious">60</onright>'
            '<onright condition="!Container(450).HasNext + !Container(450).HasPrevious">9000</onright>'
            '<pagecontrol>60</pagecontrol><scrolltime tween="cubic" easing="out">200</scrolltime>%s</control>'
            % (x, y, w, h, list_rows(450, w, row))
            + scrollbar(60, x + w, y, h, '<onleft>450</onleft><onright>9000</onright>'))


def fb_foot(x, y, w):
    return (lab(x + 32, y + 18, w - 64, 30, '[UPPERCASE]$LOCALIZE[31068][/UPPERCASE]', 'cap_16', W3) +
            '<control type="label" id="412"><left>%d</left><top>%d</top><width>%d</width><height>64</height><aligny>center</aligny>'
            '<haspath>true</haspath><font>ui_24</font><textcolor>%s</textcolor></control>' % (x + 32, y + 48, w - 64, W1))


def fb_tile(x, y, s):
    # a stack glyph; a real picture (choosing art) covers it
    return (img(x, y, s, s, 'x_deep') + icon(x + (s - 64) // 2, y + (s - 64) // 2, 64, 'aeon/icons/stack.png', 'ffffffff') +
            art(x, y, s, s, '$INFO[Container(450).ListItem.Icon]'))


FILEBROWSE = dict(kick='Kodi$INFO[Window(Home).Property(aeon.arttype), · ,]', heading=411, hkick='$LOCALIZE[31992]',
                  htitle='$INFO[Container(450).ListItem.Label]', tab_big='title',
                  pos='$INFO[Container(450).CurrentItem]$INFO[Container(450).NumItems, / ,]',
                  tile=fb_tile, left=fb_left, body=fb_body, foot=fb_foot)


def filebrowse(st):
    return M.DIM + frame(st, FILEBROWSE, (1080 - HEIGHT[st]) // 2)


# ---------------------------------------------------------------------------------------------------------------
# Player process info (DialogPlayerProcessInfo): no Kodi ids but the focus holder 5553 (OK closes). Canvas note
# 2026-11-28: "PPI: very one-dimensional. not really using Aeons color palette". Over the video, above the seek bar:
# the top band (title box, the poster as the tile, a header with the source and the hint), then the facts in three
# sections (Video, Audio, System info) as palette rows: a section row, then a key cell and a value cell per fact.
A = '$ADDON[skin.aeon.fuse %d]'
PPI_SECTIONS = [
    ('$LOCALIZE[291]', [
        (A % 32367, '$INFO[Player.Process(videowidth),,x]$INFO[Player.Process(videoheight)]$INFO[Player.Process(videoscantype)]'
                    '$INFO[Player.Process(videofps),  ·  , %s]$INFO[Player.Process(videodar),  ·  , %s]' % (A % 32368, A % 32369), 'Player.HasVideo'),
        (A % 32370, '$VAR[OSD_DynamicRange]', 'Player.HasVideo'),
        ('$LOCALIZE[291]', '$VAR[OSD_FlagVideoCodec]$INFO[VideoPlayer.VideoBitrate,  ·  , kb/s]', 'Player.HasVideo + !String.IsEmpty(VideoPlayer.VideoCodec)'),
        (A % 32371, '$INFO[Player.Process(videodecoder)]  ·  $VAR[OSD_DecoderType]', 'Player.HasVideo + !String.IsEmpty(Player.Process(videodecoder))'),
        (A % 32372, '$INFO[Player.Process(pixformat)]', 'Player.HasVideo + !String.IsEmpty(Player.Process(pixformat))'),
        (A % 32373, '$INFO[Player.Process(deintmethod)]', 'Player.HasVideo + !String.IsEmpty(Player.Process(deintmethod))')], 'Player.HasVideo'),
    ('$LOCALIZE[292]', [
        ('$LOCALIZE[292]', '$VAR[OSD_FlagAudio]$INFO[VideoPlayer.AudioLanguage,  ·  ,]$INFO[VideoPlayer.AudioBitrate,  ·  , kb/s]',
         'Player.HasVideo + !String.IsEmpty(VideoPlayer.AudioCodec)'),
        (A % 32375, '$INFO[Player.Process(audiodecoder)]$INFO[Player.Process(audiochannels),  ·  ,]$INFO[Player.Process(audiosamplerate),  ·  , %s]'
                    '$INFO[Player.Process(audiobitspersample),  ·  , %s]' % (A % 32213, A % 32211), '!String.IsEmpty(Player.Process(audiodecoder))'),
        ('$LOCALIZE[287]', '$VAR[OSD_SubtitleValue]', 'Player.HasVideo')], None),
    ('$LOCALIZE[130]', [
        (A % 32374, '$INFO[System.ScreenResolution]', None),
        (A % 32376, '$INFO[System.FPS,, %s]$INFO[System.CpuUsage,  ·  CPU ,]$INFO[System.Memory(used.percent),  ·  %s ,]' % (A % 32368, A % 32377), None)], None)]
PR = 40                          # fact rows: 3 sections + 11 facts = 560 px between the top band and the seek bar
PPI_W, PPI_KW = 1080, 260


def ppi_rows(st, x, y, w):
    kw = PPI_KW
    sp = 96 if st == 'ledger' else 0
    key_bg, val_bg = ('x_raised', 'x_panel') if st == 'ledger' else ('x_panel', 'x_raised')
    out = ''
    for title, facts, cond in PPI_SECTIONS:
        if st == 'mosaic':
            head = img(0, 0, w, PR, BOX)
        elif st == 'ledger':
            head = img(0, 0, sp, PR, BOX) + img(sp, 0, w - sp, PR, 'x_deep')
        elif st == 'bridge':
            head = img(0, 0, kw, PR, BOX) + img(kw, 0, w - kw, PR, 'x_deep')
        else:
            head = img(0, 0, w, PR, 'x_deep') + img(0, 0, kw, PR, BOX)
        head += lab(sp + 24, 0, kw - 48, PR, '[UPPERCASE]%s[/UPPERCASE]' % title, 'cap_16', 'ffffffff')
        out += '<control type="group"><width>%d</width><height>%d</height>%s%s</control>' % (w, PR, head, vis(cond))
        for k, v, c in facts:
            row = (img(0, 0, sp, PR, 'x_deep') if sp else '') + img(sp, 0, kw, PR, key_bg) + img(sp + kw, 0, w - sp - kw, PR, val_bg)
            row += img(sp + kw, PR - 1, w - sp - kw, 1, '14ffffff')
            row += lab(sp + 24, 0, kw - 32, PR, k, 'ui_22', W3) + lab(sp + kw + 24, 0, w - sp - kw - 48, PR, v, 'ui_22', W1)
            out += '<control type="group"><width>%d</width><height>%d</height>%s%s</control>' % (w, PR, row, vis(c))
    return ('<control type="grouplist"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><itemgap>0</itemgap>'
            '<orientation>vertical</orientation><usecontrolcoords>true</usecontrolcoords>%s</control>' % (x, y, w, 14 * PR, out))


def ppi(st):
    x0, y0, W = 120, 40, PPI_W
    title = '$VAR[OSD_Title]'
    kick = '$LOCALIZE[31215]'
    hint = '$LOCALIZE[31216]'
    summary = '$INFO[VideoPlayer.VideoResolution]  ·  $VAR[OSD_DynamicRange]'
    pw = 96                                  # the poster: 96 x 144 (2:3)
    o = ''
    if st == 'mosaic':
        tw = 560
        o += img(x0, y0, tw, 2 * R, BOX) + lab(x0 + 32, y0 + 22, tw - 64, 30, '[UPPERCASE]%s[/UPPERCASE]' % kick, 'cap_20', CAP)
        o += lab(x0 + 32, y0 + 52, tw - 64, 64, title, 'font37', 'ffffffff', scroll=True)
        o += M.poster_tile(x0 + tw, y0, pw, 2 * R, glyph='aeon/icons/film.png')
        hx = x0 + tw + pw
        o += img(hx, y0, W - tw - pw, 2 * R, 'x_deep') + lab(hx + 28, y0 + 22, W - tw - pw - 56, 30, hint, 'cap_20', W3)
        o += lab(hx + 28, y0 + 56, W - tw - pw - 56, 56, summary, 'ui_30_semibold', 'ffffffff')
        o += ppi_rows(st, x0, y0 + 2 * R, W)
    elif st == 'ledger':
        # the spine: the poster on top, then a palette cell beside every section row
        o += M.poster_tile(x0, y0, pw, 2 * R, glyph='aeon/icons/film.png')
        o += img(x0 + pw, y0, 640, 2 * R, 'x_deep') + lab(x0 + pw + 32, y0 + 22, 576, 30, '[UPPERCASE]%s[/UPPERCASE]' % kick, 'cap_20', W3)
        o += lab(x0 + pw + 32, y0 + 52, 576, 64, title, 'font37', 'ffffffff', scroll=True)
        hx = x0 + pw + 640
        o += img(hx, y0, W - pw - 640, 2 * R, BOX) + lab(hx + 28, y0 + 22, W - pw - 640 - 56, 30, hint, 'cap_20', CAP)
        o += lab(hx + 28, y0 + 56, W - pw - 640 - 56, 56, summary, 'ui_26_semibold', 'ffffffff')
        o += ppi_rows(st, x0, y0 + 2 * R, W)
    elif st == 'bridge':
        # the step: the header half a row lower beside the title box, the poster above its end
        tw = 560
        o += img(x0, y0, tw, 2 * R, BOX) + lab(x0 + 32, y0 + 22, tw - 64, 30, '[UPPERCASE]%s[/UPPERCASE]' % kick, 'cap_20', CAP)
        o += lab(x0 + 32, y0 + 52, tw - 64, 64, title, 'font37', 'ffffffff', scroll=True)
        hx, hw = x0 + tw, W - tw - pw
        o += img(hx, y0 + R // 2, hw, 2 * R - R // 2, 'x_deep') + lab(hx + 28, y0 + R // 2 + 8, hw - 56, 30, hint, 'cap_20', W3)
        o += lab(hx + 28, y0 + R // 2 + 40, hw - 56, 56, summary, 'ui_30_semibold', 'ffffffff')
        o += M.poster_tile(x0 + W - pw, y0, pw, 2 * R, glyph='aeon/icons/film.png')
        o += ppi_rows(st, x0, y0 + 2 * R, W)
    else:
        # Tab slab: the kicker is a tab, the slab in the palette colour carries the title and the rows 24 px in
        tab, th = 420, R // 2 + 8
        o += img(x0, y0, tab, th, BOX) + lab(x0 + 24, y0, tab - 48, th, '[UPPERCASE]%s[/UPPERCASE]' % kick, 'cap_16', 'ffffffff')
        o += img(x0 + tab, y0, W - tab - pw, th, 'x_deep') + lab(x0 + tab + 24, y0, W - tab - pw - 48, th, hint, 'cap_16', W3, align='right')
        sy = y0 + th
        o += img(x0, sy, W - pw, 2 * R - th + 14 * PR + 24, BOX)
        o += lab(x0 + 24, sy + 4, W - pw - 48 - 360, 56, title, 'ui_30_semibold', 'ffffffff', scroll=True)
        o += lab(x0 + W - pw - 24 - 360, sy + 4, 360, 56, summary, 'ui_22', CAP, align='right')
        o += M.poster_tile(x0 + W - pw, y0, pw, 2 * R, glyph='aeon/icons/film.png')
        o += ppi_rows(st, x0 + 24, y0 + 2 * R, W - pw - 48)
    return ('<control type="group"><animation effect="fade" start="0" end="100" time="200">WindowOpen</animation>'
            '<animation effect="fade" start="100" end="0" time="150">WindowClose</animation>%s</control>' % o)


BODY = {'SysInfo': lambda st: frame(st, SYSINFO), 'EventLog': lambda st: frame(st, EVENTLOG),
        'Profiles': lambda st: frame(st, PROFILES), 'SPE': spe, 'TextView': textview, 'FileBrowse': filebrowse, 'PPI': ppi}


# ---------------------------------------------------------------------------------------------------------------
def write_includes():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- GENERATED by _src/msmore_05659.py: System information, Event log, Profiles and the Smart playlist editor',
           '     in the Aeon menu styles. Do not edit by hand; change the script and run it again. -->',
           '<includes>']
    out.extend(HEAD)
    for win, fn in BODY.items():
        for st in STYLES:
            out.append(M.include('MS_%s_%s' % (win, st), fn(st)))
    out.append('</includes>\n')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    print(OUT, os.path.getsize(OUT))


def ms_includes(win, indent='\t\t'):
    return ''.join('%s<include condition="$EXP[Aeon_MS_%s]">MS_%s_%s</include>\n' % (indent, st, win, st) for st in STYLES)


def rd(p):
    return io.open(p, encoding='utf-8').read()


def wr(p, s):
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def patch_windows():
    inc = os.path.join(X, 'Includes.xml')
    s = rd(inc)
    if 'Includes_MenuStyles2.xml' not in s:
        a = '\t<include file="Includes_MenuStyles.xml"/>\n'
        assert s.count(a) == 1
        s = s.replace(a, a + '\t<include file="Includes_MenuStyles2.xml"/>\n')
        wr(inc, s)
    # System information: the whole classic body moves to SysInfo_Std (Includes_Misc.xml); the window picks a body
    win = os.path.join(X, 'SettingsSystemInfo.xml')
    s = rd(win)
    if 'MS_SysInfo' not in s:
        a = s.index('\t\t<!-- ====== cards -->')
        b = s.index('\t</controls>')
        body = s[a:b]
        s = s[:a] + ('\t\t<!-- 0.56.59 msmore: the Aeon menu styles draw their own page; every other look keeps SysInfo_Std -->\n'
                     '\t\t<include condition="!$EXP[Aeon_MS]">SysInfo_Std</include>\n' + ms_includes('SysInfo')) + s[b:]
        wr(win, s)
        misc = os.path.join(X, 'Includes_Misc.xml')
        m = rd(misc)
        assert 'name="SysInfo_Std"' not in m
        e = m.rindex('</includes>')
        m = m[:e] + ('\t<!-- 0.56.59 msmore: System information as it was (every look but the Aeon menu styles) -->\n'
                     '\t<include name="SysInfo_Std">\n' + body + '\t</include>\n') + m[e:]
        wr(misc, m)
    for f in ('SettingsSystemInfo.xml', 'EventLog.xml', 'SettingsProfile.xml'):
        p = os.path.join(X, f)
        s = rd(p)
        if 'name="rule" value="!$EXP[Aeon_MS]"' not in s:
            a = s.index('<include content="AG_TopBar">') + len('<include content="AG_TopBar">')
            s = s[:a] + '\n\t\t\t<param name="rule" value="!$EXP[Aeon_MS]"/><!-- 0.56.59 msmore: the frame has its own boxes -->' + s[a:]
            wr(p, s)
    for f, old, new_cond, win_name in (
            ('EventLog.xml', '<include condition="!$EXP[FGS]">EventLog_Classic</include>', '!$EXP[FGS] + !$EXP[Aeon_MS]', 'EventLog'),
            ('SettingsProfile.xml', '<include condition="!$EXP[FGS]">Profiles_Classic</include>', '!$EXP[FGS] + !$EXP[Aeon_MS]', 'Profiles'),
            ('SmartPlaylistEditor.xml', '<include condition="!$EXP[FGS]">SPE_Standard</include>', '!$EXP[FGS] + !$EXP[Aeon_MS]', 'SPE'),
            ('DialogTextViewer.xml', '<include condition="!$EXP[FGS]">TV_Classic</include>', '!$EXP[FGS] + !$EXP[Aeon_MS]', 'TextView'),
            ('FileBrowser.xml', '<include condition="!$EXP[FGS]">FB_Classic</include>', '!$EXP[FGS] + !$EXP[Aeon_MS]', 'FileBrowse')):
        p = os.path.join(X, f)
        s = rd(p)
        if 'MS_%s_' % win_name in s:
            continue
        assert s.count(old) == 1, f
        s = s.replace(old, old.replace('!$EXP[FGS]', new_cond, 1) + '<!-- 0.56.59 msmore -->\n' + ms_includes(win_name).rstrip('\n'))
        wr(p, s)
    # player process info: the card and the facts move to PPI_Std (Includes_Misc.xml); the focus holder stays
    p = os.path.join(X, 'DialogPlayerProcessInfo.xml')
    s = rd(p)
    if 'MS_PPI' not in s:
        a = s.index('\t\t<!-- the stats card')
        b = s.index('\t</controls>')
        body = s[a:b]
        s = s[:a] + ('\t\t<!-- 0.56.59 msmore: the Aeon menu styles draw their own panel; every other look keeps PPI_Std -->\n'
                     '\t\t<include condition="!$EXP[Aeon_MS]">PPI_Std</include>\n' + ms_includes('PPI')) + s[b:]
        wr(p, s)
        misc = os.path.join(X, 'Includes_Misc.xml')
        m = rd(misc)
        assert 'name="PPI_Std"' not in m
        e = m.rindex('</includes>')
        m = m[:e] + ('\t<!-- 0.56.59 msmore: player process info as it was (every look but the Aeon menu styles) -->\n'
                     '\t<include name="PPI_Std">\n' + body + '\t</include>\n') + m[e:]
        wr(misc, m)
    # the classic open animations would also run under the styles' own dim
    for f in ('SmartPlaylistEditor.xml', 'DialogTextViewer.xml', 'FileBrowser.xml'):
        p = os.path.join(X, f)
        s = rd(p)
        s2 = s.replace('<include condition="!$EXP[FGS]">Anim_DialogOpenClose</include>',
                       '<include condition="!$EXP[FGS] + !$EXP[Aeon_MS]">Anim_DialogOpenClose</include>')
        s2 = s2.replace('\t<include>Anim_DialogOpenClose</include>', '\t<include condition="!$EXP[Aeon_MS]">Anim_DialogOpenClose</include>')
        if s2 != s:
            wr(p, s2)


if __name__ == '__main__':
    write_includes()
    patch_windows()
    print('ok')
