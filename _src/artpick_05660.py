# -*- coding: utf-8 -*-
"""0.56.60 artpick: Choose art's picture picker (Kodi's FileBrowser in image mode, opened from an information page)
shows the saved picture (Now) beside the one you are on (New), both in the art type's own shape. Built from the
2026-11-17 canvas (mockups/art-picker-double-episodes, https://claude.ai/artifact/1G1LeYYjENtdRdbvfKeHt3; the user,
2026-12-01: "yeah we need that").
- The helper (ArtTypeWatch) keeps, while the type list is open: aeon.arttype (the label, as before), aeon.arttypeid
  (Kodi's type: poster, fanart, clearlogo, ...), aeon.artnow (the type's saved picture) and aeon.artfanart (the
  title's fanart, the ground for clear logo / clear art). The picker and the information page clear them on unload.
- Shapes: tall 2:3 (poster, key art), wide 16:9 (fanart*, landscape, thumb), banner 5.4:1, see-through (clear logo,
  logo, clear art, character art) on a strip of the title's fanart, disc (disc art) square; any other type 16:9.
  Pictures are drawn whole (keep) on a dark ground, so a picture of the wrong shape shows bars instead of being cut.
- One page per shape, picked when the picker loads; the dress comes from the shared dialog includes
  (AG_GenericDialog card, Dlg_RowFocusGrey row focus, AG_DialogButton buttons): Aeon, Aeon Glass, Fused Glass and
  Fusion each in their own.
- Left: Kodi's list (450) with each row's picture in the type's shape; under it the path (412). Right: NOW and NEW
  frames, the focused row's name under / beside NEW, the buttons (OK 413, Cancel 414, New folder 415, Mirror 416) in
  a row at the bottom.
Writes 1080i/Includes_ArtPick.xml, registers it and switches FileBrowser.xml. Repeatable.
0.57.1 (the user, 2026-12-08: "choose art modal should warn when the aspect ratio for a chosen artwork is incorrect for
the artwork type"): the helper (artpickshape.py) measures the focused picture; when its shape is wrong for the type
the NEW frame's outline turns amber and a strip at the frame's foot says "Wrong shape 16:9 · Expected 2:3".
Run from the skin folder: python _src/artpick_05660.py"""
import io
import os
import re

X = '1080i'
OUT = os.path.join(X, 'Includes_ArtPick.xml')
FB = os.path.join(X, 'FileBrowser.xml')
MARK = '<!-- 0.56.60 artpick -->'
A = '$ADDON[skin.aeon.fuse %d]'
S_NOW, S_NEW, S_SAVED, S_NONE = 32835, 32836, 32837, 32838
TYPE = 'Window(Home).Property(aeon.arttypeid)'
ON = '!String.IsEmpty(Window(Home).Property(aeon.arttype)) + Window.IsVisible(movieinformation)'


def eq(*names):
    return ' | '.join('String.IsEqual(%s,%s)' % (TYPE, n) for n in names)


SHAPES = {
    'tall': eq('poster', 'keyart'),
    'banner': eq('banner'),
    'logo': eq('clearlogo', 'logo', 'clearart', 'characterart'),
    'disc': eq('discart', 'disc'),
    'wide': 'String.StartsWith(%s,fanart) | %s' % (TYPE, eq('landscape', 'thumb')),
}
ORDER = ['tall', 'banner', 'logo', 'disc', 'wide']

W, H, PX, PY = 1600, 880, 160, 100          # the card
LW, ROW, ROWS, LT = 760, 68, 9, 112          # the list
RX = 792                                     # the right zone
NOW = '$INFO[Window(Home).Property(aeon.artnow)]'
NEWP = '$INFO[Container(450).ListItem.Icon]'
NEW_NONE = 'String.IsEmpty(Container(450).ListItem.Icon) | Container(450).ListItem.IsFolder'
NOW_NONE = 'String.IsEmpty(Window(Home).Property(aeon.artnow))'
FANART = '$INFO[Window(Home).Property(aeon.artfanart)]'
FLIP = 'Skin.HasSetting(aeon.artflip)'
BAD = '!String.IsEmpty(Window(Home).Property(aeon.artbad))'
AMBER = 'ffffb020'
S_WRONG, S_EXPECTED = 32865, 32866


def img(x, y, w, h, tex, col='', aspect='', vis='', bg=False):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s'
            '<texture%s%s>%s</texture>%s</control>'
            % (x, y, w, h, '<aspectratio>%s</aspectratio>' % aspect if aspect else '',
               ' background="true"' if bg else '', ' colordiffuse="%s"' % col if col else '', tex,
               '<visible>%s</visible>' % vis if vis else ''))


def lab(x, y, w, h, text, font, col, align='left', vis='', scroll=False, wrap=False):
    return ('<control type="%s"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align>'
            '<aligny>%s</aligny><font>%s</font><textcolor>%s</textcolor>%s<label>%s</label>%s</control>'
            % ('textbox' if wrap else 'label', x, y, w, h, align, 'top' if wrap else 'center', font, col,
               '<scroll>true</scroll>' if scroll else '', text, '<visible>%s</visible>' % vis if vis else ''))


def frame_line(x, y, w, h, vis='', c='ffffffff'):
    """the NEW frame: a 3 px white outline (amber while the picture has the wrong shape, 0.57.1)"""
    if vis == '' and c == 'ffffffff':
        return frame_line(x, y, w, h, '!' + BAD) + frame_line(x, y, w, h, BAD, AMBER)
    return (img(x - 3, y - 3, w + 6, 3, 'common/white.png', c, vis=vis) + img(x - 3, y + h, w + 6, 3, 'common/white.png', c, vis=vis) +
            img(x - 3, y, 3, h, 'common/white.png', c, vis=vis) + img(x + w, y, 3, h, 'common/white.png', c, vis=vis))


def picture(x, y, w, h, info, none_vis, shape, mirror=False):
    """a frame: dark ground, the picture whole; logos on the dimmed fanart strip; 'No picture' when there is none.
    mirror (the NEW frame, 0.56.61): drawn flipped while Mirror image is on, as Kodi will save it"""
    o = img(x, y, w, h, 'common/white.png', 'ff101114')
    px, py, pw, ph = x, y, w, h
    if shape == 'logo':
        o += img(x, y, w, h, FANART, 'ff6b6b6b', 'scale', bg=True)
        px, py, pw, ph = x + 48, y + 24, w - 96, h - 48
    if mirror:
        o += img(px, py, pw, ph, info, aspect='keep', bg=True, vis='!' + FLIP)
        o += img(px, py, pw, ph, info, aspect='keep', bg=True, vis=FLIP).replace('<texture', '<texture flipx="true"', 1)
    else:
        o += img(px, py, pw, ph, info, aspect='keep', bg=True)
    o += lab(x, y, w, h, A % S_NONE, 'ui_22', '80ffffff', align='center', vis=none_vis)
    if mirror:
        # 0.57.1: the wrong-shape warning across the frame's foot (a picture of the wrong shape leaves a bar there)
        # one line in the wide frames; two in the narrow ones (poster, disc), where one line would have to scroll
        wrong = '%s  $INFO[Window(Home).Property(aeon.artshape)]' % (A % S_WRONG)
        want = '%s  $INFO[Window(Home).Property(aeon.artwant)]' % (A % S_EXPECTED)
        sh = 40 if w >= 500 else 66
        o += ('<control type="group"><visible>%s</visible>' % BAD + img(x, y + h - sh, w, sh, 'common/white.png', 'e6000000') +
              img(x, y + h - sh, w, 2, 'common/white.png', AMBER))
        if w >= 500:
            o += lab(x + 12, y + h - sh + 2, w - 24, sh - 2, '[COLOR %s]%s[/COLOR]   ·   %s' % (AMBER, wrong, want),
                     'small_20', 'ffffffff', align='center')
        else:
            o += (lab(x + 12, y + h - sh + 6, w - 24, 28, wrong, 'small_20', AMBER, align='center') +
                  lab(x + 12, y + h - sh + 32, w - 24, 28, want, 'small_20', 'ffffffff', align='center'))
        o += '</control>'
    return o


def kicker(x, y, w, text, col):
    if text == A % S_NEW:
        # 0.56.61: "New · Mirror image" while Mirror image is on
        return (lab(x, y, w, 28, '[UPPERCASE]%s[/UPPERCASE]' % text, 'cap_16', col, vis='!' + FLIP) +
                lab(x, y, w, 28, '[UPPERCASE]%s  ·  $LOCALIZE[749][/UPPERCASE]' % text, 'cap_16', col, vis=FLIP))
    return lab(x, y, w, 28, '[UPPERCASE]%s[/UPPERCASE]' % text, 'cap_16', col)


def right_zone(shape):
    o = ''
    now_cap = A % S_SAVED
    new_cap = '$INFO[Container(450).ListItem.Label]'
    new_sub = '$INFO[Container(450).ListItem.Label2]'
    if shape in ('tall', 'disc'):
        fw, fh = (340, 510) if shape == 'tall' else (340, 340)
        x1, x2, fy = RX + 16, RX + 16 + fw + 32, LT + 36
        o += kicker(x1, LT, fw, A % S_NOW, '99ffffff') + kicker(x2, LT, fw, A % S_NEW, 'ffffffff')
        o += picture(x1, fy, fw, fh, NOW, NOW_NONE, shape) + picture(x2, fy, fw, fh, NEWP, NEW_NONE, shape, True) + frame_line(x2, fy, fw, fh)
        cy = fy + fh + 16
        o += lab(x1, cy, fw, 32, now_cap, 'ui_22', 'ccffffff') + lab(x2, cy, fw, 32, new_cap, 'ui_22_semibold', 'ffffffff', scroll=True)
        o += lab(x2, cy + 34, fw, 28, new_sub, 'small_20', '88ffffff')
    else:
        fw, fh = {'wide': (448, 252), 'banner': (760, 141), 'logo': (760, 220)}[shape]
        x1 = RX + 16
        gap = (LT + 36, LT + 36 + fh + (60 if shape != 'wide' else 50) + 36)
        for n, (kick, col, info, none, cap, sub) in enumerate(((A % S_NOW, '99ffffff', NOW, NOW_NONE, now_cap, ''),
                                                               (A % S_NEW, 'ffffffff', NEWP, NEW_NONE, new_cap, new_sub))):
            fy = gap[n]
            o += kicker(x1, fy - 36, fw, kick, col)
            o += picture(x1, fy, fw, fh, info, none, shape, bool(n))
            if n:
                o += frame_line(x1, fy, fw, fh)
            if shape == 'wide':
                # the names beside the frames; the long release names wrap
                cx, cw = x1 + fw + 32, W - 24 - (x1 + fw + 32)
                if n:
                    o += lab(cx, fy, cw, fh, '%s[CR][COLOR 88ffffff]%s[/COLOR]' % (cap, sub), 'ui_22_semibold', 'ffffffff', wrap=True)
                else:
                    o += lab(cx, fy, cw, fh, cap, 'ui_22', 'ccffffff', wrap=True)
            else:
                o += lab(x1, fy + fh + 10, fw, 32, cap if not sub else '%s   [COLOR 88ffffff]%s[/COLOR]' % (cap, sub),
                         'ui_22_semibold' if n else 'ui_22', 'ffffffff' if n else 'ccffffff', scroll=bool(n))
    return o


def thumb(shape):
    """the row's picture box (24, 7, 96 x 54) in the type's shape"""
    box = {'tall': (24 + 30, 7, 36, 54), 'banner': (24, 7 + 18, 96, 18), 'disc': (24 + 21, 7, 54, 54)}.get(shape, (24, 7, 96, 54))
    o = img(24, 7, 96, 54, 'common/white.png', 'ff101114')
    if shape == 'logo':
        o += img(24, 7, 96, 54, FANART, 'ff6b6b6b', 'scale', bg=True)
    # 0.56.61: Browse... lists folders; Kodi's DefaultFolder.png is not in the skin, so they get the menu folder glyph
    return (o + img(box[0], box[1], box[2], box[3], '$INFO[ListItem.Icon]', aspect='keep', bg=True, vis='!ListItem.IsFolder') +
            img(24 + 32, 7 + 11, 32, 32, 'common/aeon_mi_folder.png', '99ffffff', 'keep', vis='ListItem.IsFolder'))


def rows(shape):
    line = ('<control type="image"><left>0</left><bottom>0</bottom><width>%d</width><height>1</height>'
            '<texture colordiffuse="30ffffff">common/hairline.png</texture><visible>!$EXP[Aeon_Fused]</visible></control>' % LW)
    item = (line + thumb(shape) +
            '<control type="label"><left>144</left><top>0</top><width>%d</width><height>%d</height><aligny>center</aligny>'
            '<font>ui_24_semibold</font><textcolor>$VAR[AG_Ink2]</textcolor><label>$INFO[ListItem.Label]</label></control>' % (LW - 144 - 24, ROW))
    foc = (line + '<include content="Dlg_RowFocusGrey"><param name="fg_l" value="12"/><param name="fg_r" value="12"/>'
           '<param name="list_id" value="450"/><param name="width" value="%d"/><param name="height" value="%d"/></include>' % (LW, ROW) +
           thumb(shape) +
           '<control type="label"><left>144</left><top>0</top><width>%d</width><height>%d</height><aligny>center</aligny>'
           '<font>ui_24_bold</font><textcolor>$VAR[AG_Ink2]</textcolor><label>$INFO[ListItem.Label]</label>'
           '<visible>!Control.HasFocus(450)</visible></control>'
           '<control type="label"><left>144</left><top>0</top><width>%d</width><height>%d</height><aligny>center</aligny>'
           '<font>ui_24_bold</font><textcolor>$VAR[Aeon_OnBarInk]</textcolor><scroll>true</scroll><label>$INFO[ListItem.Label]</label>'
           '<visible>Control.HasFocus(450)</visible></control>' % (LW - 144 - 24, ROW, LW - 144 - 24, ROW))
    return ('<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s</focusedlayout>'
            % (LW, ROW, item, LW, ROW, foc))


def page(shape):
    o = '<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>' % (PX, PY, W, H)
    # a deeper dim than the shared dialogs': the information page's text must not read through the card
    o += img(-PX, -PY, 1920, 1080, 'common/white.png', 'b4000000')
    # 0.56.61 (the user): Fused Glass / Fusion cards are see-through, so the page still showed faintly; a second layer
    # takes the dim there to about 88 % black
    o += img(-PX, -PY, 1920, 1080, 'common/white.png', '99000000', vis='$EXP[Aeon_FGlass]')
    o += ('<include content="AG_GenericDialog"><param name="width" value="%d"/><param name="height" value="%d"/>'
          '<param name="header_id" value="411"/><param name="header_visible" value="false"/>'
          '<param name="kicker" value="$INFO[Container(450).CurrentItem]$INFO[Container(450).NumItems, / ,]"/></include>' % (W, H))
    o += ('<control type="label"><left>40</left><top>0</top><width>%d</width><height>88</height><aligny>center</aligny>'
          '<font>ui_28_bold</font><textcolor>$VAR[AG_Ink]</textcolor>'
          '<label>$INFO[Control.GetLabel(411)]  ·  [CAPITALIZE]$INFO[Window(Home).Property(aeon.arttype)][/CAPITALIZE]</label></control>' % (W - 320))
    o += ('<control type="list" id="450"><left>0</left><top>%d</top><width>%d</width><height>%d</height>'
          '<onup>450</onup><ondown>450</ondown><onleft>9000</onleft>'
          '<onright condition="Container(450).HasNext | Container(450).HasPrevious">60</onright>'
          '<onright condition="!Container(450).HasNext + !Container(450).HasPrevious">9000</onright>'
          '<pagecontrol>60</pagecontrol><scrolltime tween="cubic" easing="out">200</scrolltime>%s</control>'
          % (LT, LW, ROW * ROWS, rows(shape)))
    o += ('<include content="AG_Scrollbar"><param name="id" value="60"/><param name="left" value="%d"/><param name="top" value="%d"/>'
          '<param name="height" value="%d"/></include>' % (LW + 4, LT, ROW * ROWS))
    o += img(40, 744, LW - 40, 1, 'common/white.png', '30ffffff')
    o += ('<control type="label" id="412"><left>40</left><top>756</top><width>%d</width><height>40</height><haspath>true</haspath>'
          '<font>num_20</font><textcolor>$VAR[AG_Ink3]</textcolor>'
          '<visible>!String.StartsWith(Container(450).ListItem.FolderPath,thumb://)</visible></control>' % (LW - 40))
    o += right_zone(shape)
    btn = ''.join('<include content="AG_DialogButton"><param name="id" value="%d"/><param name="label" value="%s"/>'
                  '<param name="width" value="%d"/>%s</include>'
                  % (i, l, w, ('<param name="visible" value="Control.IsEnabled(%d)"/>' % i if i in (415, 416) else '') +
                     ('<param name="onclick" value="Skin.ToggleSetting(aeon.artflip)"/>' if i == 416 else ''))
                  for i, l, w in ((413, '$LOCALIZE[186]', 180), (414, '$LOCALIZE[222]', 180), (415, '$LOCALIZE[119]', 200), (416, '$LOCALIZE[749]', 220)))
    o += ('<control type="grouplist" id="9000"><left>%d</left><top>%d</top><width>%d</width><height>68</height>'
          '<orientation>horizontal</orientation><itemgap>12</itemgap><usecontrolcoords>true</usecontrolcoords>'
          '<onleft>450</onleft><onright>noop</onright><onup>450</onup><ondown>450</ondown>%s</control>'
          % (RX + 16, H - 68 - 40, W - RX - 16 - 24, btn))
    return o + '</control>'


def main():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- GENERATED by _src/artpick_05660.py: Choose art\'s picker, Now beside New in the art type\'s shape.',
           '     Do not edit by hand; change the script and run it again. -->', '<includes>',
           '\t<expression name="ArtPick_On">%s</expression>' % ON.replace('&', '&amp;')]
    other = []
    for sh in ORDER[:-1]:
        out.append('\t<expression name="ArtPick_%s">%s</expression>' % (sh.capitalize(), SHAPES[sh]))
        other.append('!$EXP[ArtPick_%s]' % sh.capitalize())
    for sh in ORDER:
        out.append('\t<include name="ArtPick_%s">\n%s\n\t</include>' % (sh, page(sh)))
    out.append('</includes>\n')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    # the window: the art pages first; every other page only when it is not Choose art
    s = io.open(FB, encoding='utf-8').read()
    a = s.index('<controls>') + len('<controls>')
    e = s.rindex('</controls>')
    body = s[a:e]
    if MARK in body:
        body = body[body.index(MARK + '\n') + len(MARK + '\n'):]
        body = body.replace(' + !$EXP[ArtPick_On]">', '">')
    body = re.sub(r'<include condition="([^"]*)">', lambda m: '<include condition="%s + !$EXP[ArtPick_On]">' % m.group(1), body)
    inc = []
    for sh in ORDER[:-1]:
        inc.append('<include condition="$EXP[ArtPick_On] + $EXP[ArtPick_%s]">ArtPick_%s</include>' % (sh.capitalize(), sh))
    inc.append('<include condition="$EXP[ArtPick_On] + %s">ArtPick_wide</include>' % ' + '.join(other))
    s = s[:a] + '\n\t\t' + '\n\t\t'.join(inc) + MARK + '\n' + body + s[e:]
    # 0.56.61: the picker no longer clears the type properties when it closes. Browse... reloads the window, which
    # then lost them and fell back to the plain file browser; the information page's unload clears them instead (and
    # the helper refreshes Now after a pick). The picker only resets Mirror image (Kodi starts every open unmirrored).
    s = re.sub(r'\n\t<onunload>ClearProperty\(aeon\.art(type|typeid|now|fanart),home\)</onunload>', '', s)
    if '<onunload>Skin.Reset(aeon.artflip)</onunload>' not in s:
        s = s.replace('<controls>', '<onunload>Skin.Reset(aeon.artflip)</onunload>\n\t<controls>', 1)
    io.open(FB, 'w', encoding='utf-8', newline='\n').write(s)
    vi = os.path.join(X, 'DialogVideoInfo.xml')
    s = io.open(vi, encoding='utf-8').read()
    for p in ('aeon.arttypeid', 'aeon.artnow', 'aeon.artfanart'):
        u = '<onunload>ClearProperty(%s,home)</onunload>' % p
        if u not in s:
            s = s.replace('<onunload>ClearProperty(aeon.arttype,home)</onunload>', '<onunload>ClearProperty(aeon.arttype,home)</onunload>\n\t' + u, 1)
    if '<onunload>Skin.Reset(aeon.artflip)</onunload>' not in s:
        s = s.replace('<onunload>ClearProperty(aeon.arttype,home)</onunload>',
                      '<onunload>ClearProperty(aeon.arttype,home)</onunload>\n\t<onunload>Skin.Reset(aeon.artflip)</onunload>', 1)
    io.open(vi, 'w', encoding='utf-8', newline='').write(s)
    ip = os.path.join(X, 'Includes.xml')
    s = io.open(ip, encoding='utf-8').read()
    if 'Includes_ArtPick.xml' not in s:
        a = '\t<include file="Includes_OptPages.xml"/>\n'
        assert s.count(a) == 1
        s = s.replace(a, a + '\t<include file="Includes_ArtPick.xml"/>\n')
        io.open(ip, 'w', encoding='utf-8', newline='').write(s)
    print('ok')


if __name__ == '__main__':
    main()
