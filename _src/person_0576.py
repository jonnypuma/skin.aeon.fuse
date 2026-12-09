# -*- coding: utf-8 -*-
"""0.57.6 the person page (window 1180, Custom_1180_Person.xml + Includes_Person.xml), from the cast of the
information page. The user, 2026-12-08: "when clicking on an actor thumb you get A, then when you push down you get C
the timeline, push down again and you get a poster wall of other work not in library" (mockups A_infotwin, C_timeline,
B_wall in skin.glass/mockups/person-page).

How OK on a cast member gets here: Kodi's own list 50 runs no <onclick>; Kodi searches the library and shows a select
dialog (or "no results"). List 50 marks itself (Window(Home).Property(aeon.castpick)) while it has the focus; with the
mark DialogSelect / DialogConfirm draw nothing (PP_CastHop) and run RunScript(script.aeon.helper,person,cast), which
closes them and opens window 1180 (helper person.py: data, plugin.py part=lib|axis|wall|pics: lists).

Pages (one group slides up 1080 px a page):
  A   9100 tabs: 9101 In your library (-> 5101), 9102 Films / 9103 TV shows (-> wall filtered), 9104 Biography
      (text viewer), 9105 Pictures (-> 5301 overlay). Disabled (dimmed) when empty.
  C   5101 library titles on the time line (11 on screen, centred when fewer), 5102 the axis (84 columns of 20 px, the career spread over them),
      the leader lines one helper picture per first-visible title (aeon.pp.tl + ListItemPosition(0) idx).
  W   9200 filters (9201 All, 9202 Films, 9203 TV shows), 5201 the wall (8 x 2), info bar.
Looks: FGS draws the Fused Glass style header, tab cells and rounded shapes; Fused Glass rounded; Aeon and Aeon Glass
hard edges and their own pill buttons (AG_Tex_ButtonPrimary).

Usage: python _src/person_0576.py [Font.xml path (the box keeps its own copy: patch a copy of it)]. Repeatable."""
import io
import os
import re
import sys

from PIL import Image, ImageDraw

SKIN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
X = os.path.join(SKIN, '1080i')
MARK = '<!-- 0.57.6 person -->'
GOLD = 'ffe8b04b'
NAV = '$ADDON[skin.aeon.fuse %d]'


def S(n):
    return NAV % n


def P(name):
    return 'Window(Home).Property(aeon.pp.%s)' % name


def I(name):
    return '$INFO[%s]' % P(name)


def read(name):
    return io.open(os.path.join(X, name), encoding='utf-8').read()


def write(name, text):
    io.open(os.path.join(X, name), 'w', encoding='utf-8', newline='\n').write(text)


# ---------------------------------------------------------------- pictures
def mask(w, h, r):
    p = os.path.join(SKIN, 'media', 'fg', 'm%dx%d.png' % (w, h))
    ss = 4
    a = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(a).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=r * ss, fill=255)
    im = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    im.putalpha(a.resize((w, h), Image.LANCZOS))
    im.save(p, optimize=True)


# ---------------------------------------------------------------- fonts
FONTS = {'pp_name_92': ('aeon_title_66', 92)}
NEEDED = ['aeon_title_66', 'title_50', 'ui_28_semibold', 'st_ui_22', 'st_ui_24', 'st_ui_28', 'st_ui_28_bold',
          'uc_st_ui_22_bold', 'lb_small_20_bold', 'lb_small_20_semibold', 'lb_small_20', 'st_body_26', 'st_body_24',
          'lb_serif_30', 'lb_ui_22_bold', 'lb_ui_22_semibold', 'st_small_20']


def fonts(path):
    s = io.open(path, encoding='utf-8').read()
    out, pos = [], 0
    for m in re.finditer(r'(<fontset[^>]*>)(.*?)(</fontset>)', s, re.S):
        body = m.group(2)
        names = set(re.findall(r'<name>([^<]+)</name>', body))
        missing = [n for n in NEEDED if n not in names and n not in FONTS]
        if missing:
            print('  fontset %s lacks %s' % (re.search(r'id="([^"]*)"', m.group(1)).group(1), missing))
        for new, (base, size) in FONTS.items():
            body = re.sub(r'\s*<font>\s*<name>%s</name>.*?</font>' % new, '', body, flags=re.S)
            fm = re.search(r'([ \t]*)<font>\s*<name>%s</name>(.*?)</font>' % base, body, re.S)
            if not fm:
                raise SystemExit('no %s in a fontset' % base)
            block = fm.group(0).replace('<name>%s</name>' % base, '<name>%s</name>' % new)
            block = re.sub(r'<size>\d+</size>', '<size>%d</size>' % size, block)
            body = body[:fm.end()] + '\n' + block.rstrip() + body[fm.end():]
        out.append(s[pos:m.start()] + m.group(1) + body + m.group(3))
        pos = m.end()
    out.append(s[pos:])
    io.open(path, 'w', encoding='utf-8', newline='\n').write(''.join(out))


# ---------------------------------------------------------------- controls
def img(x, y, w, h, tex, cd=None, vis=None, extra='', diffuse=None, aspect=None, bg=False, border=None, fade=None):
    t = '<control type="image"><left>%s</left><top>%s</top><width>%s</width><height>%s</height>' % (x, y, w, h)
    if aspect:
        t += '<aspectratio%s>%s</aspectratio>' % (' scalediffuse="false"' if diffuse and aspect == 'scale' else '', aspect)
    if fade:
        t += '<fadetime>%d</fadetime>' % fade
    attrs = ''
    if border:
        attrs += ' border="%s"' % border
    if cd:
        attrs += ' colordiffuse="%s"' % cd
    if diffuse:
        attrs += ' diffuse="%s"' % diffuse
    if bg:
        attrs += ' background="true"'
    t += '<texture%s>%s</texture>' % (attrs, tex)
    if vis:
        t += '<visible>%s</visible>' % vis
    return t + extra + '</control>'


def lab(x, y, w, h, text, font, col='ffffffff', vis=None, align='left', aligny='center', extra='', scroll=False):
    t = ('<control type="label"><left>%s</left><top>%s</top><width>%s</width><height>%s</height><font>%s</font>'
         '<textcolor>%s</textcolor><align>%s</align><aligny>%s</aligny><label>%s</label>'
         % (x, y, w, h, font, col, align, aligny, text))
    if scroll:
        t += '<scroll>true</scroll>'
    if vis:
        t += '<visible>%s</visible>' % vis
    return t + extra + '</control>'


def group(inner, x=0, y=0, w=None, h=None, vis=None, extra=''):
    t = '<control type="group"><left>%s</left><top>%s</top>' % (x, y)
    if w:
        t += '<width>%s</width><height>%s</height>' % (w, h)
    if vis:
        t += '<visible>%s</visible>' % vis
    return t + extra + inner + '</control>'


def slide(cond, dx, dy, t=340):
    return ('<animation type="Conditional" condition="%s + !Skin.HasSetting(aeon.reducemotion)" reversible="true">'
            '<effect type="slide" start="0,0" end="%d,%d" time="%d" tween="sine" easing="inout"/></animation>'
            '<animation type="Conditional" condition="%s + Skin.HasSetting(aeon.reducemotion)" reversible="true">'
            '<effect type="slide" start="0,0" end="%d,%d" time="0"/></animation>' % (cond, dx, dy, t, cond, dx, dy))


ROUND = 'Skin.HasSetting(aeon.fglass)'
SQUARE = '!Skin.HasSetting(aeon.fglass)'
HAS = lambda name: 'Integer.IsGreater(%s,0)' % P(name)


def picture(x, y, w, h, tex, m, shadow=False, ring=None, fallback=None):
    """A picture with rounded corners in Fused Glass (mask m) and square ones in Aeon / Aeon Glass."""
    t = ''
    if shadow:
        t += img(x - 40, y - 40, w + 80, h + 80, 'fg/sh16.png', '$VAR[FG_ShadowColM]', 'Skin.HasSetting(aeon.fglass) + $EXP[FGS_ShadowOn]', border=56)
    t += img(x, y, w, h, 'common/white.png', '22ffffff', ROUND, diffuse=m)
    t += img(x, y, w, h, 'common/white.png', '22ffffff', SQUARE)
    if fallback:
        t += img(x + w // 2 - 48, y + h // 2 - 48, 96, 96, fallback, '59ffffff')
    t += img(x, y, w, h, tex, None, ROUND, diffuse=m, aspect='scale', bg=True, fade=200)
    t += img(x, y, w, h, tex, None, SQUARE, aspect='scale', bg=True, fade=200)
    return t


def focus_ring(x, y, w, h, vis):
    """The focus mark round a picture: a gold ring (Fused Glass, 3 px out; gold since 0.57.7 as on the information
    page) or a square frame."""
    return (img(x - 5, y - 5, w + 10, h + 10, 'fg/ring12.png', 'fg_mark', vis + ' + ' + ROUND, border=15) +   # gold (0.57.7)
            img(x - 4, y - 4, w + 8, h + 8, 'aeon/psc_frame6.png', 'ffffffff', vis + ' + ' + SQUARE, border=6))


PARTS = (('lib', False), ('axis', False), ('wall', True), ('pics', False))
EMPTY = 'special://profile/addon_data/script.aeon.helper/person/empty/'


def plugin(part, kind=False):
    """0.57.7: $VAR[PP_Src<part>] (src_vars): the helper's empty folder while a person loads (the lists drop the last
    person's items, no Python run), the plugin once the helper has written the person's file and set aeon.pp.src
    (id=..&t=..) in one go. With id and t apart every list was asked three times per page (empty, new id with the
    old t, then right): 12 plugin runs side by side kept the time line row ~5 s behind the page on the box. An
    empty path would not do: Kodi then keeps the old items (the last person's posters for seconds)."""
    return '$VAR[PP_Src%s]' % part.capitalize()


def src_vars():
    out = ''
    for part, kind in PARTS:
        out += ('\t<variable name="PP_Src%s"><value condition="String.IsEmpty(Window(Home).Property(aeon.pp.src))">%s</value>'
                '<value>plugin://script.aeon.helper/?info=person&amp;part=%s&amp;$INFO[Window(Home).Property(aeon.pp.src)]%s'
                '</value></variable><!-- 0.57.7 -->\n'
                % (part.capitalize(), EMPTY, part, '&amp;kind=$INFO[Window(Home).Property(aeon.pp.kind)]' if kind else ''))
    return out


# ---------------------------------------------------------------- page A
def page_a():
    t = picture(120, 120, 300, 450, I('thumb'), 'fg/m300x450.png', shadow=True, fallback='DefaultActor.png')
    t += lab(120, 588, 300, 40, I('years'), 'ui_28_semibold')
    rows = ''
    for sid, key in ((32895, 'born'), (32896, 'place'), (32897, 'died'), (32898, 'known')):
        rows += lab(0, 0, 300, 38, '[COLOR 8cffffff]%s[/COLOR]  %s' % (S(sid), I(key)), 'st_ui_22', 'e6ffffff',
                    '!String.IsEmpty(%s)' % P(key))
    t += ('<control type="grouplist"><left>120</left><top>636</top><width>300</width><height>160</height>'
          '<orientation>vertical</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>%s</control>' % rows)
    t += lab(480, 114, 1340, 130, '$INFO[%s]' % P('name'), 'pp_name_92')
    t += lab(482, 248, 1338, 36, I('knownfor'), 'uc_st_ui_22_bold', GOLD, 'String.IsEmpty(%s)' % P('note'))
    t += lab(482, 248, 1338, 36, I('note'), 'st_ui_24', 'b3ffffff', '!String.IsEmpty(%s)' % P('note'))
    chips = ''
    for i in range(5):
        chip = I('chip%d' % i)
        for vis, tex, border in ((ROUND, 'fg/e20.png', '20'), (SQUARE, 'aeon/psc_frame6.png', '6')):
            chips += ('<control type="button"><width min="60" max="600">auto</width><height>40</height>'
                      '<label>[UPPERCASE]%s[/UPPERCASE]</label><font>lb_small_20_bold</font><textcolor>f0ffffff</textcolor>'
                      '<disabledcolor>f0ffffff</disabledcolor><align>center</align><aligny>center</aligny><textoffsetx>18</textoffsetx>'
                      '<enable>false</enable><texturenofocus border="%s" colordiffuse="66ffffff">%s</texturenofocus>'
                      '<texturefocus border="%s" colordiffuse="66ffffff">%s</texturefocus>'
                      '<visible>!String.IsEmpty(%s) + %s</visible></control>' % (chip, border, tex, border, tex, P('chip%d' % i), vis))
    t += ('<control type="grouplist"><left>480</left><top>306</top><width>1340</width><height>40</height>'
          '<orientation>horizontal</orientation><itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords>%s</control>' % chips)
    t += ('<control type="textbox"><left>480</left><top>376</top><width>860</width><height>187</height><font>st_body_26</font>'
          '<textcolor>d9ffffff</textcolor><label>%s</label><autoscroll>false</autoscroll></control>' % I('bio'))
    t += '<include>PP_Tabs</include>'
    # where Down goes
    t += group(lab(0, 951, 1920, 36, '[UPPERCASE]%s[/UPPERCASE]' % S(32908), 'lb_small_20_semibold', 'ccffffff', align='center') +
               img(948, 992, 24, 24, 'aeon/icons/chevron_down.png', 'ddffffff'),
               vis='ControlGroup(9100).HasFocus() + %s' % HAS('nlib'))
    t += group(lab(0, 951, 1920, 36, '[UPPERCASE]%s[/UPPERCASE]' % S(32909), 'lb_small_20_semibold', 'ccffffff', align='center') +
               img(948, 992, 24, 24, 'aeon/icons/chevron_down.png', 'ddffffff'),
               vis='ControlGroup(9100).HasFocus() + !%s + %s' % (HAS('nlib'), HAS('nwall')))
    return t


TABS = [(9101, 32908, 260, 'SetFocus(5101)', HAS('nlib')),
        (9102, 31331, 170, 'SetProperty(aeon.pp.kind,movie,home)|SetFocus(5201)', HAS('nfilms')),
        (9103, 31378, 200, 'SetProperty(aeon.pp.kind,tv,home)|SetFocus(5201)', HAS('nshows')),
        (9104, 32905, 220, 'RunScript(script.aeon.helper,person,bio)', '!String.IsEmpty(%s)' % P('bio')),
        (9105, 32906, 210, 'SetFocus(5301)', HAS('pics'))]
TAB_DOWN = ('<ondown condition="%s">5101</ondown><ondown condition="!%s + %s">ClearProperty(aeon.pp.kind,home)</ondown>'
            '<ondown condition="!%s + %s">5201</ondown>' % (HAS('nlib'), HAS('nlib'), HAS('nwall'), HAS('nlib'), HAS('nwall')))


def label_of(sid):
    return S(sid) if sid >= 32000 else '$LOCALIZE[%d]' % sid


def tabs_fgs():
    cells = ''
    for cid, sid, w, click, enable in TABS:
        clicks = ''.join('<onclick>%s</onclick>' % c for c in click.split('|'))
        cells += ('<control type="button" id="%d"><width>%d</width><height>69</height><font>uc_st_ui_22_bold</font>'
                  '<textcolor>ccffffff</textcolor><focusedcolor>ffffffff</focusedcolor><disabledcolor>40ffffff</disabledcolor>'
                  '<align>center</align><aligny>center</aligny><label>%s</label>'
                  '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_dk.png</texturefocus>'
                  '<texturenofocus border="0,0,1,0" colordiffuse="24ffffff">fg/fgs_sep_r.png</texturenofocus>'
                  '<enable>%s</enable>%s</control>' % (cid, w, label_of(sid), enable, clicks))
    return (img(480, 640, 1340, 1, 'common/white.png', '24ffffff') + img(480, 710, 1340, 1, 'common/white.png', '24ffffff') +
            img(480, 640, 1, 71, 'common/white.png', '24ffffff') +
            '<control type="grouplist" id="9100"><left>481</left><top>641</top><width>1339</width><height>69</height>'
            '<orientation>horizontal</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>'
            '<onup>noop</onup><onleft>noop</onleft><onright>noop</onright>%s%s</control>' % (TAB_DOWN, cells))


def tabs_classic():
    cells = ''
    for cid, sid, w, click, enable in TABS:
        clicks = ''.join('<onclick>%s</onclick>' % c for c in click.split('|'))
        cells += ('<control type="button" id="%d"><width min="150" max="420">auto</width><height>button_h</height>'
                  '<font>lb_ui_22_bold</font><textcolor>$VAR[AG_Ink]</textcolor><focusedcolor>$VAR[AG_FocusInk]</focusedcolor>'
                  '<disabledcolor>$VAR[AG_Ink2]</disabledcolor><align>center</align><aligny>center</aligny>'
                  '<textoffsetx>28</textoffsetx><label>%s</label><include>AG_Tex_ButtonPrimary</include>'
                  '<enable>%s</enable>%s</control>' % (cid, label_of(sid), enable, clicks))
    return ('<control type="grouplist" id="9100"><left>480</left><top>648</top><width>1340</width><height>56</height>'
            '<orientation>horizontal</orientation><itemgap>14</itemgap><usecontrolcoords>true</usecontrolcoords>'
            '<onup>noop</onup><onleft>noop</onleft><onright>noop</onright>%s%s</control>' % (TAB_DOWN, cells))


# ---------------------------------------------------------------- page C
def page_c():
    t = img(120, 130, 190, 190, 'common/white.png', '22ffffff', ROUND, diffuse='aeon/mask_circle.png')
    t += img(120, 130, 190, 190, I('thumb'), None, ROUND, diffuse='aeon/mask_circle.png', aspect='scale', bg=True)
    t += img(120, 130, 190, 190, 'common/white.png', '22ffffff', SQUARE)
    t += img(120, 130, 190, 190, I('thumb'), None, SQUARE, aspect='scale', bg=True)
    t += lab(346, 112, 1474, 100, '$INFO[%s]' % P('name'), 'aeon_title_66')
    t += lab(348, 214, 1472, 36, '%s$INFO[%s,   ·   ,]' % (I('dates'), P('placefull')), 'st_ui_24', 'b8ffffff')
    t += ('<control type="textbox"><left>348</left><top>258</top><width>1150</width><height>72</height><font>st_body_24</font>'
          '<textcolor>bdffffff</textcolor><label>%s</label><autoscroll>false</autoscroll></control>' % I('bio'))
    # the library titles; fewer than 11 sit in the middle (the helper's leader pictures are drawn the same way)
    # 0.57.7: everything 6 px down in a 246 px row and the list 6 px up: the focus ring (5 px out) is not clipped
    item = lambda f: '<control type="group"><top>6</top>%s</control>' % (picture(11, 0, 128, 192, '$INFO[ListItem.Art(poster)]', 'fg/m128x192.png', fallback='DefaultVideo.png') +
                      img(101, 8, 30, 30, 'aeon/circle_24.png', '99000000', 'Integer.IsGreater(ListItem.PlayCount,0)') +
                      img(107, 14, 18, 18, 'aeon/icons/check.png', 'ffffffff', 'Integer.IsGreater(ListItem.PlayCount,0)') +
                      ('<control type="progress"><left>25</left><top>174</top><width>100</width><height>6</height>'
                       '<info>ListItem.PercentPlayed</info><texturebg colordiffuse="55ffffff">common/white.png</texturebg>'
                       '<midtexture colordiffuse="%s">common/white.png</midtexture>'
                       '<visible>Integer.IsGreater(ListItem.PercentPlayed,0) + !Integer.IsGreater(ListItem.PlayCount,0)</visible>'
                       '</control>' % GOLD) +
                      (focus_ring(11, 0, 128, 192, 'Control.HasFocus(5101)') if f else '') +
                      lab(0, 206, 150, 30, '$INFO[ListItem.Year]', 'lb_small_20_semibold', 'f0ffffff' if f else 'a6ffffff', align='center'))
    centre = ''.join('<animation effect="slide" end="%d,0" time="0" condition="String.IsEqual(%s,%d)">Conditional</animation>'
                     % ((11 - n) * 75, P('nlib'), n) for n in range(1, 11))
    t += ('<control type="list" id="5101"><left>135</left><top>460</top><width>1650</width><height>246</height>'
          '<orientation>horizontal</orientation><preloaditems>1</preloaditems><scrolltime tween="cubic" easing="out">200</scrolltime>'
          '%s<onup>9101</onup><onleft>noop</onleft><onright>noop</onright>'
          '<ondown condition="%s">ClearProperty(aeon.pp.kind,home)</ondown><ondown condition="%s">5201</ondown>'
          '<onback>9101</onback>'
          '<onclick>RunScript(script.aeon.helper,person,open,$INFO[ListItem.DBType],$INFO[ListItem.DBID])</onclick>'
          '<content>%s</content>'
          '<itemlayout width="150" height="246">%s</itemlayout><focusedlayout width="150" height="246">%s</focusedlayout>'
          '</control>' % (centre, HAS('nwall'), HAS('nwall'), plugin('lib'), item(False), item(True)))
    # leader lines (one picture per first-visible title), the axis
    t += img(0, 700, 1920, 112, '%s$INFO[Container(5101).ListItemPosition(0).Property(aeon.pp.idx)].png' % I('tl'),
             '96e8b04b', '!String.IsEmpty(%s)' % P('tl'))
    t += img(120, 811, 1700, 2, 'common/white.png', '5affffff')
    # one 20 px column: decade tick on the axis (y 21), the library mark on it, up to six dots of other work below,
    # the decade under the dots
    col = (img(9, 11, 2, 20, 'common/white.png', '8cffffff', '!String.IsEmpty(ListItem.Label)') +
           ''.join(img(7, 41 + 9 * k, 6, 6, 'aeon/circle_12.png', '50ffffff', 'Integer.IsGreater(ListItem.Property(n),%d) + %s' % (k, ROUND)) +
                   img(7, 41 + 9 * k, 6, 6, 'common/white.png', '50ffffff', 'Integer.IsGreater(ListItem.Property(n),%d) + %s' % (k, SQUARE))
                   for k in range(6)) +
           img(3, 14, 14, 14, 'aeon/circle_24.png', GOLD, '!String.IsEmpty(ListItem.Property(lib)) + ' + ROUND) +
           img(4, 15, 12, 12, 'common/white.png', GOLD, '!String.IsEmpty(ListItem.Property(lib)) + ' + SQUARE) +
           img(-3, 8, 26, 26, 'aeon/ring_circle.png', 'ffffffff',
               'Control.HasFocus(5101) + String.IsEqual(ListItem.Property(col),Container(5101).ListItem.Property(aeon.pp.col)) + ' + ROUND) +
           img(-1, 10, 22, 22, 'aeon/psc_frame6.png', 'ffffffff',
               'Control.HasFocus(5101) + String.IsEqual(ListItem.Property(col),Container(5101).ListItem.Property(aeon.pp.col)) + ' + SQUARE, border=3) +
           lab(-50, 96, 120, 30, '$INFO[ListItem.Label]', 'lb_ui_22_semibold', 'b3ffffff', align='center'))
    t += ('<control type="list" id="5102"><left>130</left><top>790</top><width>1680</width><height>130</height>'
          '<orientation>horizontal</orientation><onup>5101</onup><ondown>5101</ondown><onleft>5101</onleft><onright>5101</onright>'
          '<content>%s</content><itemlayout width="20" height="130">%s</itemlayout><focusedlayout width="20" height="130">%s</focusedlayout>'
          '</control>' % (plugin('axis'), col, col))
    # the focused title, and what the marks mean
    t += ('<control type="grouplist"><left>120</left><top>956</top><width>1280</width><height>44</height><orientation>horizontal</orientation>'
          '<itemgap>16</itemgap><usecontrolcoords>true</usecontrolcoords>%s%s</control>'
          % (lab(0, 0, 'auto', 44, '$INFO[Container(5101).ListItem.Label]', 'lb_serif_30'),
             lab(0, 4, 'auto', 40, '$INFO[Container(5101).ListItem.Property(aeon.pp.line)]', 'st_ui_24', 'c8ffffff')))
    t += ('<control type="grouplist"><left>1400</left><top>960</top><width>420</width><height>36</height><orientation>horizontal</orientation>'
          '<align>right</align><itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords>%s%s%s%s</control>'
          % (img(0, 11, 14, 14, 'aeon/circle_24.png', GOLD), lab(0, 0, 'auto', 36, S(32908), 'st_ui_22', 'b3ffffff'),
             img(14, 14, 8, 8, 'aeon/circle_12.png', '73ffffff'), lab(0, 0, 'auto', 36, S(32911), 'st_ui_22', '99ffffff')))
    return t


# ---------------------------------------------------------------- page W
def kind_label(kind, sid, count):
    cond = 'String.IsEmpty(%s)' % P('kind') if not kind else 'String.IsEqual(%s,%s)' % (P('kind'), kind)
    return cond, '%s%s' % (label_of(sid), '$INFO[%s,  ,]' % P(count) if count else '')


def wall_up():
    """Up from the wall lands on the filter in use (the grouplist alone would go back to the last one focused)"""
    out = ''
    for cid, kind in ((9201, ''), (9202, 'movie'), (9203, 'tv')):
        cond = 'String.IsEmpty(%s)' % P('kind') if not kind else 'String.IsEqual(%s,%s)' % (P('kind'), kind)
        out += '<onup condition="%s + %s">%d</onup><onup condition="%s + %s">%d</onup>' % (cond, ROUND, cid, cond, SQUARE, cid + 10)
    return out


def page_w():
    t = img(120, 112, 96, 96, I('thumb'), None, ROUND, diffuse='aeon/mask_circle.png', aspect='scale', bg=True)
    t += img(120, 112, 96, 96, I('thumb'), None, SQUARE, aspect='scale', bg=True)
    t += lab(240, 108, 860, 64, '$INFO[%s]' % P('name'), 'title_50')
    t += lab(242, 172, 860, 36, '%s$INFO[%s,  ·  ,]' % (S(32909), P('nwall')), 'st_ui_24', 'b3ffffff')
    pills = ''
    for cid, kind, sid, count, enable in ((9201, '', 32912, 'nwall', HAS('nwall')), (9202, 'movie', 31331, 'nfilms', HAS('nfilms')),
                                          (9203, 'tv', 31378, 'nshows', HAS('nshows'))):
        cond, text = kind_label(kind, sid, count)
        click = ('SetProperty(aeon.pp.kind,%s,home)' % kind) if kind else 'ClearProperty(aeon.pp.kind,home)'
        for vis, tex, border in ((ROUND, 'fg/e24.png', '24'), (SQUARE, 'aeon/psc_frame6.png', '6')):
            pills += ('<control type="button" id="%d"><width min="120" max="420">auto</width><height>48</height>'
                      '<label>%s</label><font>st_ui_22</font><textcolor>b3ffffff</textcolor><focusedcolor>ffffffff</focusedcolor>'
                      '<disabledcolor>40ffffff</disabledcolor><align>center</align><aligny>center</aligny><textoffsetx>22</textoffsetx>'
                      '<texturenofocus border="%s" colordiffuse="46ffffff">%s</texturenofocus>'
                      '<texturefocus border="%s" colordiffuse="ffffffff">%s</texturefocus>'
                      '<enable>%s</enable><onclick>%s</onclick><visible>%s</visible></control>'
                      % (cid if vis == ROUND else cid + 10, '$VAR[PP_Kind%d]' % cid, border, tex, border, tex, enable, click, vis))
    up = ('<onup condition="%s">5101</onup><onup condition="!%s">9101</onup>' % (HAS('nlib'), HAS('nlib')))
    t += ('<control type="grouplist" id="9200"><left>1100</left><top>136</top><width>720</width><height>48</height>'
          '<orientation>horizontal</orientation><align>right</align><itemgap>12</itemgap><usecontrolcoords>true</usecontrolcoords>'
          '%s<ondown>5201</ondown><onleft>noop</onleft><onright>noop</onright>'
          '<onback condition="%s">5101</onback><onback condition="!%s">9100</onback>%s</control>'
          % (up, HAS('nlib'), HAS('nlib'), pills))
    # 0.57.8 (user: "supergirl poster highlight outline there is clipped again"): as the time line in 0.57.7, the tile
    # 6 px down and the panel 6 px up, so the ring (5 px out) of the top row is inside the panel, which clips
    tile = lambda f: '<control type="group"><top>6</top>%s</control>' % (
        picture(31, 0, 156, 234, '$INFO[ListItem.Art(poster)]', 'fg/m156x234.png', fallback='DefaultVideo.png') +
        (focus_ring(31, 0, 156, 234, 'Control.HasFocus(5201)') if f else '') +
        lab(0, 248, 219, 32, '$INFO[ListItem.Label]', 'st_ui_22', 'ffffffff' if f else 'a6ffffff', align='center', scroll=f))
    t += ('<control type="panel" id="5201"><left>85</left><top>250</top><width>1752</width><height>606</height>'
          '<orientation>vertical</orientation><preloaditems>2</preloaditems><scrolltime tween="cubic" easing="out">200</scrolltime>'
          '%s<ondown>noop</ondown><onleft>noop</onleft><onright>noop</onright>'
          '<onback condition="%s">5101</onback><onback condition="!%s">9100</onback>'
          '<content>%s</content><itemlayout width="219" height="300">%s</itemlayout><focusedlayout width="219" height="300">%s</focusedlayout>'
          '</control>' % (wall_up(), HAS('nlib'), HAS('nlib'), plugin('wall', kind=True), tile(False), tile(True)))
    # the focused title
    bar = (img(96, 926, 1728, 110, 'fg/r28.png', 'b30a0c10', ROUND, border=28) +
           img(96, 926, 1728, 110, 'fg/e28.png', '1fffffff', ROUND, border=28) +
           img(96, 926, 1728, 110, 'common/white.png', 'b30a0c10', SQUARE) +
           ('<control type="grouplist"><left>128</left><top>958</top><width>1380</width><height>46</height><orientation>horizontal</orientation>'
            '<itemgap>16</itemgap><usecontrolcoords>true</usecontrolcoords>%s%s</control>'
            % (lab(0, 0, 'auto', 46, '$INFO[Container(5201).ListItem.Label]', 'lb_serif_30'),
               lab(0, 4, 'auto', 42, '$INFO[Container(5201).ListItem.Property(aeon.pp.line)]', 'st_ui_24', 'c8ffffff'))))
    for vis, tex, border in ((ROUND, 'fg/e22.png', '22'), (SQUARE, 'aeon/psc_frame6.png', '6')):
        bar += ('<control type="grouplist"><left>1300</left><top>959</top><width>492</width><height>44</height><orientation>horizontal</orientation>'
                '<align>right</align><usecontrolcoords>true</usecontrolcoords><visible>%s</visible>'
                '<control type="button"><width min="60" max="492">auto</width><height>44</height><label>%s</label><font>lb_small_20_semibold</font>'
                '<textcolor>%s</textcolor><disabledcolor>%s</disabledcolor><align>center</align><aligny>center</aligny><textoffsetx>20</textoffsetx>'
                '<enable>false</enable><texturenofocus border="%s" colordiffuse="c8e8b04b">%s</texturenofocus>'
                '<texturefocus border="%s" colordiffuse="c8e8b04b">%s</texturefocus></control></control>'
                % (vis, S(32909), GOLD, GOLD, border, tex, border, tex))
    t += group(bar, vis='Integer.IsGreater(Container(5201).NumItems,0)')
    return t


def pictures():
    shot = (img(20, 0, 440, 660, '$INFO[ListItem.Art(thumb)]', None, ROUND, diffuse='fg/m300x450.png', aspect='keep', bg=True) +
            img(20, 0, 440, 660, '$INFO[ListItem.Art(thumb)]', None, SQUARE, aspect='keep', bg=True))
    dim = lambda f: group(shot, extra='<animation effect="fade" start="100" end="40" time="0" condition="%s">Conditional</animation>'
                          % ('false' if f else 'true'))
    # the list stands outside the hidden group and may take focus while hidden (allowhiddenfocus): Kodi fills a hidden
    # list only then, and an empty list cannot hold focus (Back would close the page)
    fade = '<animation effect="fade" time="200">VisibleChange</animation>'
    return (group(img(0, 0, 1920, 1080, 'common/white.png', 'ff08090c') +
                  lab(120, 112, 1680, 50, '%s  ·  $INFO[%s]' % (S(32906), P('name')), 'st_ui_28_bold'),
                  vis='Control.HasFocus(5301)', extra=fade) +
            '<control type="list" id="5301"><left>0</left><top>210</top><width>1920</width><height>660</height>'
            '<visible allowhiddenfocus="true">Control.HasFocus(5301)</visible>%s'
            '<orientation>horizontal</orientation>'
            '<scrolltime tween="cubic" easing="out">220</scrolltime>'
            '<onup>9105</onup><ondown>9105</ondown><onback>9105</onback><content>%s</content>'
            '<itemlayout width="480" height="660">%s</itemlayout><focusedlayout width="480" height="660">%s</focusedlayout></control>'
            % (fade, plugin('pics'), dim(False), dim(True)))


# ---------------------------------------------------------------- the window
def window():
    page = (slide('Control.HasFocus(5101)', 0, -1080) +
            slide('[Control.HasFocus(5201) | ControlGroup(9200).HasFocus()]', 0, -2160))
    bgs = (img(0, 0, 1920, 1080, 'common/white.png', 'ff08090c') +
           img(0, 0, 1920, 1080, I('fanart'), None, '!Skin.HasSetting(aeon.nobackdrop)', aspect='scale', bg=True, fade=300) +
           img(0, 0, 1920, 1080, 'fg/fgs_vi_l.png') + img(0, 0, 1920, 1080, 'fg/fgs_vi_b.png') +
           img(0, 0, 1920, 1080, 'common/white.png', 'b308090c', 'Control.HasFocus(5101)',
               extra='<animation effect="fade" time="300">VisibleChange</animation>') +
           img(0, 0, 1920, 1080, 'common/white.png', 'ee08090c', '[Control.HasFocus(5201) | ControlGroup(9200).HasFocus()]',
               extra='<animation effect="fade" time="300">VisibleChange</animation>'))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!-- GENERATED by _src/person_0576.py: the person page (cast OK on the information page). -->\n'
            '<window type="dialog" id="1180">\n'
            '\t<defaultcontrol always="true">9100</defaultcontrol>\n'
            '\t<onunload>ClearProperty(aeon.pp.kind,home)</onunload>\n'
            '\t<include>Anim_DialogOpenClose</include>\n'
            '\t<controls>\n'
            '\t\t%s\n'
            '\t\t<include condition="$EXP[FGS]">PP_HeaderFGS</include>\n'
            '\t\t<include condition="!$EXP[FGS]">PP_HeaderClassic</include>\n'
            '\t\t<include>Aeon_ClockBox</include>\n'
            '\t\t<control type="group">%s\n'
            '\t\t\t<control type="group"><top>0</top>%s</control>\n'
            '\t\t\t<control type="group"><top>1080</top>%s</control>\n'
            '\t\t\t<control type="group"><top>2160</top>%s</control>\n'
            '\t\t</control>\n'
            '\t\t%s\n'
            '\t</controls>\n'
            '</window>\n' % (bgs, page, page_a(), page_c(), page_w(), pictures()))


def includes():
    kinds = ''
    for cid, kind, sid, count in ((9201, '', 32912, 'nwall'), (9202, 'movie', 31331, 'nfilms'), (9203, 'tv', 31378, 'nshows')):
        cond, text = kind_label(kind, sid, count)
        kinds += ('\t<variable name="PP_Kind%d"><value condition="%s">[COLOR %s]%s[/COLOR]</value><value>%s</value></variable>\n'
                  % (cid, cond, GOLD, text, text))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!-- GENERATED by _src/person_0576.py: the person page (window 1180). -->\n'
            '<includes>\n'
            '\t<include name="PP_HeaderFGS"><include content="FGS_DlgHeader"><param name="lead" value="%s"/>'
            '<param name="leadvis" value="true"/><param name="label" value="$LOCALIZE[31573]"/></include></include>\n'
            '\t<include name="PP_HeaderClassic">'
            '<control type="group"><visible>Skin.HasSetting(aeon.vglass)</visible><include>AG_MoodLine</include></control>'
            '<control type="group"><visible>!Skin.HasSetting(aeon.vglass)</visible><include content="Aeon_MenuHeader">'
            '<param name="lead" value="%s"/><param name="label" value="$LOCALIZE[31573]"/></include></control></include>\n'
            '\t<include name="PP_Tabs"><include condition="$EXP[FGS]">PP_TabsFGS</include>'
            '<include condition="!$EXP[FGS]">PP_TabsClassic</include></include>\n'
            '\t<include name="PP_TabsFGS">%s</include>\n'
            '\t<include name="PP_TabsClassic">%s</include>\n'
            '%s'
            '</includes>\n' % (S(32894), S(32894), tabs_fgs(), tabs_classic(), kinds + src_vars()))


# ---------------------------------------------------------------- hooks in Kodi's own dialogs
HOP = ('!String.IsEmpty(Window(Home).Property(aeon.castpick)) + Window.IsVisible(movieinformation) + '
       '!Window.IsVisible(1180)')


def hooks():
    s = read('Expressions.xml')
    s = re.sub(r'\t<expression name="PP_CastHop">[^\n]*\n', '', s)
    s = s.replace('</includes>', '\t<expression name="PP_CastHop">%s</expression>%s\n</includes>' % (HOP, MARK))
    write('Expressions.xml', s)

    s = read('Includes.xml')
    if 'Includes_Person.xml' not in s:
        s = s.replace('\t<include file="Includes_VidMgr.xml"/>', '\t<include file="Includes_VidMgr.xml"/>\n\t<include file="Includes_Person.xml"/>')
        write('Includes.xml', s)

    s = read('Includes_VideoInfo.xml')
    s = re.sub(r'<onfocus condition="!String.IsEqual\(Container\(50\).ListItem.DBType,movie\)">SetProperty\(aeon.castpick,1,home\)</onfocus>'
               r'<onunfocus>ClearProperty\(aeon.castpick,home\)</onunfocus>' + re.escape(MARK), '', s)
    hook = ('<onfocus condition="!String.IsEqual(Container(50).ListItem.DBType,movie)">SetProperty(aeon.castpick,1,home)</onfocus>'
            '<onunfocus>ClearProperty(aeon.castpick,home)</onunfocus>' + MARK)
    n = s.count('<control type="list" id="50">')
    assert n == 2, n
    s = s.replace('<control type="list" id="50">', '<control type="list" id="50">' + hook)
    write('Includes_VideoInfo.xml', s)

    s = read('DialogVideoInfo.xml')
    if 'aeon.castpick' not in s:
        s = s.replace('\t<onunload>ClearProperty(aeon.trailer,home)</onunload>',
                      '\t<onunload>ClearProperty(aeon.trailer,home)</onunload>\n\t<onunload>ClearProperty(aeon.castpick,home)</onunload>' + MARK)
        write('DialogVideoInfo.xml', s)

    hide = '<animation effect="fade" start="0" end="0" time="0" condition="$EXP[PP_CastHop]">Conditional</animation>'
    s = read('DialogSelect.xml')
    if 'PP_CastHop' not in s:
        s = s.replace('\t<controls>\n', '\t<onload condition="$EXP[PP_CastHop]">RunScript(script.aeon.helper,person,cast)</onload>%s\n'
                      '\t<controls>\n\t\t<control type="group">%s%s\n' % (MARK, hide, MARK), 1)
        s = s.replace('\t</controls>\n</window>', '\t\t</control>\n\t</controls>\n</window>')
        write('DialogSelect.xml', s)
    s = read('DialogConfirm.xml')
    if 'PP_CastHop' not in s:
        s = s.replace('\t<controls>\n\t\t<control type="group">\n',
                      '\t<onload condition="$EXP[PP_CastHop] + Window.IsActive(okdialog)">RunScript(script.aeon.helper,person,cast)</onload>%s\n'
                      '\t<controls>\n\t\t<control type="group">%s%s\n' % (MARK, hide, MARK), 1)
        assert 'PP_CastHop]">Conditional' in s
        write('DialogConfirm.xml', s)


def main():
    mask(128, 192, 12)
    fonts(sys.argv[1] if len(sys.argv) > 1 else os.path.join(X, 'Font.xml'))
    write('Custom_1180_Person.xml', window())
    write('Includes_Person.xml', includes())
    hooks()
    print('person page written')


if __name__ == '__main__':
    main()
