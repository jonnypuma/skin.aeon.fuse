# -*- coding: utf-8 -*-
"""0.56.60 optpages: the Home menu's option pages (Widget screen options 1162, Spotlight 1163, Planner spotlight 1169,
Live TV on Home 1170) remade for Aeon, Aeon Glass and Fused Glass (the user, 2026-12-01: "remake them please"). Until
now those looks showed the plain classic page (rows at x 140 on a flat ground); Fusion has had its own since 0.56.53.
- Aeon (menu styles Mosaic / Ledger / Bridge / Tab slab): the style's Settings-page frame (msmore_05659.frame): the
  title box "Home menu" + the page name, the header with the Home item's name, the page's glyph as the tile, what the
  page does in the left column, the rows in the body (name left, value right, the white bar with dark ink).
- Aeon Glass and Fused Glass: the Skin settings screen: backdrop, "Aeon Fuse  <page>" header and clock, one card
  (Aeon_Glass: hard-edged frosted in Aeon Glass, rounded in Fused Glass) 120-1820 / 108-960, the title band (the page
  and the item, what it does, rule at 191), rows 70 high from 191 with the settings rows' hairline and the look's own
  focus (Aeon_TexRowFocus / Aeon_OnBarInk); Aeon Glass rows run card edge to card edge, Fused Glass rows keep 12 px.
- Aeon with the Fuse menu style: the card too, on that style's deep ground (0.56.61; it kept the classic page before).
Every button keeps its id, actions, navigation and visibility (taken from Spot<id>_Classic); the row name and value
become the button's label / label2, so hidden rows leave no gap (the rows sit in a grouplist). Repeatable.
Run from the skin folder after fgspot_05653.py: python _src/optpages_05660.py"""
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ms_menus as M  # noqa: E402
import msmore_05659 as MM  # noqa: E402  (importing writes nothing)

R, BOX, W1, W2, W3 = M.R, M.BOX, M.W1, M.W2, M.W3
img, lab, icon, textbox = M.img, M.lab, M.icon, M.textbox
X = '1080i'
INC = os.path.join(X, 'Includes_Fused.xml')
OUT = os.path.join(X, 'Includes_OptPages.xml')
MARK = '<!-- 0.56.60 optpages -->'
WINDOWS = {1162: ('Custom_1162_SpotlightOptions.xml', 'aeon/icons/layers.png'),
           1163: ('Custom_1163_Spotlight.xml', 'aeon/icons/star.png'),
           1169: ('Custom_1169_PlannerSpotlight.xml', 'aeon/icons/clock.png'),
           1170: ('Custom_1170_LiveTV.xml', 'aeon/icons/tv.png')}
ROWLINE = 'aeon/ms/rowline.png'
CL, CR, CT, CB, BAND, PITCH = 120, 1820, 108, 960, 191, 70


def classic(t, wid):
    n = '<include name="Spot%d_Classic">' % wid
    a = t.index(n) + len(n)
    return t[a:t.index('</include>\n\t<!-- end Spot%d_Classic -->' % wid, a)]


def parse(body):
    """-> title (page, item), description, [(button inner xml, id, name, value)] in order"""
    title = re.search(r'<left>140</left><top>70</top>.*?<label>(.*?)</label>', body, re.S).group(1)
    page, item = re.sub(r'\[/?UPPERCASE\]', '', title).split('  -  ')
    desc = re.search(r'<left>140</left><top>126</top>.*?<label>(.*?)</label>', body, re.S).group(1)
    rows = []
    for m in re.finditer(r'<control type="button" id="(\d+)">(.*?)</control>', body, re.S):
        cid, inner = m.group(1), m.group(2)
        top = re.search(r'<top>(\d+)</top>', inner).group(1)
        name = value = ''
        # the row's labels: same top, the not-focused copy
        for lm in re.finditer(r'<control type="label"><left>(\d+)</left><top>%s</top>(.*?)</control>' % top, body, re.S):
            lb = lm.group(2)
            v = re.search(r'<visible>(.*?)</visible>', lb)
            if v and not re.match(r'^\[?!', v.group(1)):
                continue
            text = re.search(r'<label>(.*?)</label>', lb).group(1)
            if '<align>right</align>' in lb:
                value = value or text
            else:
                name = name or text
        keep = re.sub(r'\s*<(left|top|width|height)>-?\d+</\1>', '', inner)
        keep = keep.replace('<label></label>', '').replace('<include>Aeon_TexRowFocus</include>', '').replace('<texturenofocus />', '')
        rows.append((keep.strip(), cid, name, value))
    return page, item, desc, rows


def button(cid, keep, name, value, w, h, font, normal, focus_tex, nofocus_tex, ink, offset):
    return ('<control type="button" id="%s"><width>%d</width><height>%d</height><font>%s</font><textcolor>%s</textcolor>'
            '<focusedcolor>%s</focusedcolor><textoffsetx>%d</textoffsetx><aligny>center</aligny><pulseonselect>false</pulseonselect>'
            '%s%s<label>%s</label><label2>%s</label2>%s</control>'
            % (cid, w, h, font, normal, ink, offset, focus_tex, nofocus_tex, name, value, keep))


def rows_list(x, y, w, h, rows, mk):
    return ('<control type="grouplist"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><itemgap>0</itemgap>'
            '<orientation>vertical</orientation><usecontrolcoords>true</usecontrolcoords>%s</control>'
            % (x, y, w, h, ''.join(mk(*r) for r in rows)))


# --------------------------------------------------------------------------------------------- Aeon menu styles
def ms_page(wid, page, item, desc, rows, glyph):
    def body(x, y, w, n):
        def mk(keep, cid, name, value):
            return button(cid, keep, name, value, w, R, 'ui_24', W1,
                          '<texturefocus colordiffuse="aeon_white">common/white.png</texturefocus>',
                          '<texturenofocus border="24,0,24,0" colordiffuse="16ffffff">%s</texturenofocus>' % ROWLINE,
                          'aeon_onbar', 32)
        return rows_list(x, y, w, n * R, rows, mk)

    def left(x, y, w, n):
        return textbox(x + 32, y + 28, w - 64, n * R - 56, desc, 'ui_22', W2)

    P = dict(kick='$LOCALIZE[31732]', title=page, hkick='Aeon Fuse', htitle=item, pos='',
             tile=lambda x, y, s: MM.tile_glyph(x, y, s, glyph), left=left, body=body, foot=None, wide=60)

    def f(st):
        return M.DIM + MM.frame(st, P, (1080 - MM.HEIGHT[st]) // 2)
    return f


# --------------------------------------------------------------------------------------------- Aeon Glass / Fused Glass
def card_page(page, item, desc, rows):
    def mk(inset):
        def f(keep, cid, name, value):
            return button(cid, keep, name, value, CR - CL - 2 * inset, PITCH, 'st_ui_24_semibold', 'ccffffff',
                          '<include>Aeon_TexRowFocus</include>',
                          '<texturenofocus border="24,0,24,0" colordiffuse="16ffffff">%s</texturenofocus>' % ROWLINE,
                          '$VAR[Aeon_OnBarInk]', 24)
        return f
    o = ('<control type="image"><width>1920</width><height>1080</height><texture colordiffuse="$VAR[AG_Ground]">common/white.png</texture></control>'
         '<control type="group"><visible>$EXP[Aeon_VGlass]</visible><include>Aeon_Backdrop</include></control>'
         # 0.56.61: the Fuse menu style's ground, as on its Skin settings screen (deep ground, soft glow top left)
         '<control type="image"><width>1920</width><height>1080</height><texture colordiffuse="x_deep">common/white.png</texture>'
         '<visible>$EXP[Aeon_Fused]</visible></control>'
         '<control type="image"><left>-300</left><top>-300</top><width>1400</width><height>1000</height>'
         '<texture colordiffuse="14ffffff">aeon/glow_soft.png</texture><visible>$EXP[Aeon_Fused]</visible></control>'
         '<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
         '<include content="Aeon_Glass"><param name="fgs" value="true"/></include></control>' % (CL, CT, CR - CL, CB - CT))
    o += ('<include content="Aeon_MenuHeader"><param name="lead" value="Aeon Fuse"/><param name="label" value="%s"/></include>'
          '<include>Aeon_ClockBox</include>' % page)
    o += ('<control type="label"><left>%d</left><top>116</top><width>%d</width><height>40</height><aligny>center</aligny>'
          '<font>st_ui_30_semibold</font><textcolor>$VAR[AG_Ink]</textcolor><label>[UPPERCASE]%s  -  %s[/UPPERCASE]</label></control>'
          '<control type="label"><left>%d</left><top>154</top><width>%d</width><height>30</height><aligny>center</aligny>'
          '<font>st_small_20</font><textcolor>99ffffff</textcolor><label>%s</label></control>'
          % (CL + 24, CR - CL - 48, page, item, CL + 24, CR - CL - 48, desc))
    o += ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>1</height>'
          '<texture colordiffuse="22ffffff">common/white.png</texture></control>' % (CL, BAND, CR - CL))
    rh = CB - BAND - 12
    o += ('<control type="group"><visible>!$EXP[Aeon_FGlass]</visible>%s</control>' % rows_list(CL, BAND, CR - CL, rh, rows, mk(0)))
    o += ('<control type="group"><visible>$EXP[Aeon_FGlass]</visible>%s</control>' % rows_list(CL + 12, BAND + 4, CR - CL - 24, rh, rows, mk(12)))
    return o


# --------------------------------------------------------------------------------------------- write
def main():
    t = io.open(INC, encoding='utf-8').read()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- GENERATED by _src/optpages_05660.py: the Home menu option pages (1162, 1163, 1169, 1170) in Aeon (menu styles),',
           '     Aeon Glass and Fused Glass. Do not edit by hand; change the script and run it again. -->', '<includes>']
    for wid, (fname, glyph) in sorted(WINDOWS.items()):
        page, item, desc, rows = parse(classic(t, wid))
        f = ms_page(wid, page, item, desc, rows, glyph)
        for st in M.STYLES:
            out.append(M.include('Opt%d_MS_%s' % (wid, st), f(st)))
        out.append(M.include('Opt%d_Card' % wid, card_page(page, item, desc, rows)))
        # the window: Fusion, the Aeon styles, the card (Aeon Glass, Fused Glass, the Fuse menu style)
        p = os.path.join(X, fname)
        s = io.open(p, encoding='utf-8').read()
        a = s.index('<controls>') + len('<controls>')
        e = s.rindex('</controls>')
        inc = ['<include condition="$EXP[Aeon_FGlass] + $EXP[FGS]">Spot%d_FGS</include>' % wid]
        inc += ['<include condition="$EXP[Aeon_MS_%s]">Opt%d_MS_%s</include>' % (st, wid, st) for st in M.STYLES]
        # 0.56.61: the Fuse menu style (Aeon / Aeon Glass) gets the card too; the classic page is no longer used
        inc += ['<include condition="!$EXP[Aeon_MS] + !$EXP[FGS]">Opt%d_Card</include>' % wid]
        s = s[:a] + '\n\t\t' + MARK + '\n\t\t' + '\n\t\t'.join(inc) + '\n\t' + s[e:]
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        print('window %d: %d rows (%s)' % (wid, len(rows), ', '.join(r[1] for r in rows)))
    out.append('</includes>\n')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    ip = os.path.join(X, 'Includes.xml')
    s = io.open(ip, encoding='utf-8').read()
    if 'Includes_OptPages.xml' not in s:
        a = '\t<include file="Includes_MenuStyles3.xml"/>\n'
        assert s.count(a) == 1
        s = s.replace(a, a + '\t<include file="Includes_OptPages.xml"/>\n')
        io.open(ip, 'w', encoding='utf-8', newline='').write(s)


if __name__ == '__main__':
    main()
