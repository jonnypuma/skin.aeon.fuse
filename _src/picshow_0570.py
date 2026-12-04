# -*- coding: utf-8 -*-
"""0.57.0 Pictures > Showcase, the approved Aeon 2 ideas board (canvas 9dbV5SVnX2JrVdt9whh4qP, round 2,
skin.glass/mockups/aeon2-ideas/project/R2Showcase*.dc.html, R2Folder*.dc.html; the user 2026-12-02: "Aeon 2 ideas:
folder showcase, music player strip - all look great", then "start building the Aeon 2 ideas").

New views in the Pictures window (MyPics.xml), one view in the picker ("Showcase"), four containers of one view type
(biginfo), so Kodi swaps them by themselves (CGUIViewControl keeps the type and takes the first visible container):
- 540 Showcase, while the folder holds folders: one big card per item (860), the neighbours dimmed at both edges; the
  folder's name large on its card, "3 folders · 9 photos · 3 - 4 Oct 2026" and its count (helper picshow.py); a top band
  as tall as the clock dock and flush with it: the view's name, the A-Z letters (the focused item's letter lit, the
  letters the folder has bright), the scroll bar under it; Up opens the library side strip.
- a folder with photos only opens in the Showcase folder view picked in Skin settings > Libraries (aeon.picfolder):
  541 Photo wall (A, default), 542 Film strip (B), 543 Mosaic (C).
Aeon and Aeon Glass draw the hard-edged boards; Fused Glass and Fusion the same layout in rounded cards and pills.
Writes Includes_Aeon_Showcase.xml (new), patches MyPics.xml, Includes.xml, FG_BlurSrc, the side strip (Slideshow,
Folder view items), adds Skin settings row 9509 and the strings. Run from the skin folder; repeatable. Run pickmode,
themefix, ok_only after it like every row generator."""
import io
import os
import re
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.join(HERE, '..')
D = os.path.join(SKIN, '1080i')
sys.path.insert(0, HERE)
SS = 4

FG = '$EXP[Aeon_FGlass]'
AE = '!$EXP[Aeon_FGlass]'
LETTERS = '#ABCDEFGHIJKLMNOPQRSTUVWXYZ'
PICFOLDER = 'Skin.String(aeon.picfolder)'
WALL = '[String.IsEmpty(%s) | String.IsEqual(%s,wall)]' % (PICFOLDER, PICFOLDER)
FILM = 'String.IsEqual(%s,film)' % PICFOLDER
MOSAIC = 'String.IsEqual(%s,mosaic)' % PICFOLDER
UP = ('<onup condition="!Skin.HasSetting(aeon.kiosk)">ActivateWindow(1160)</onup>'
      '<onup condition="Skin.HasSetting(aeon.kiosk)">noop</onup>')
S = lambda n: '$ADDON[skin.aeon.fuse %d]' % n          # noqa: E731


# ------------------------------------------------------------------------------------------------------------ textures
def save(im, *path):
    im.save(os.path.join(SKIN, 'media', *path), optimize=True)


def rr(w, h, r, fill=True, width=0, inset=0):
    im = Image.new('L', (w * SS, h * SS), 0)
    d = ImageDraw.Draw(im)
    box = (inset * SS, inset * SS, (w - inset) * SS - 1, (h - inset) * SS - 1)
    if fill:
        d.rounded_rectangle(box, radius=r * SS, fill=255)
    else:
        d.rounded_rectangle(box, radius=r * SS, outline=255, width=width * SS)
    im = im.resize((w, h), Image.LANCZOS)
    out = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    out.putalpha(im)
    return out


def textures():
    for w, h, r in ((860, 860, 28), (438, 240, 16), (1320, 742, 28), (276, 155, 16), (570, 320, 16)):
        save(rr(w, h, r), 'fg', 'm%dx%d.png' % (w, h))
    save(rr(66, 66, 28, False, 1), 'fg', 'psc_edge28.png')
    # the Mosaic's name fade: the photo's rounded foot (r16 bottom corners only)
    im = rr(490, 160, 16).crop((0, 32, 490, 160))
    save(im, 'fg', 'rbot16_490x128.png')          # 1 px edge, r28 (border 30)
    save(rr(36, 48, 18), 'fg', 'psc_vpill.png')                     # the lit letter (Fused Glass)
    save(rr(36, 48, 18, False, 2), 'fg', 'psc_vpill_ring.png')      # the lit letter (Fusion: white ink, a ring)
    # Aeon: a 6 px frame inside a square (border 6)
    im = Image.new('RGBA', (16, 16), (255, 255, 255, 255))
    ImageDraw.Draw(im).rectangle((6, 6, 9, 9), fill=(255, 255, 255, 0))
    save(im, 'aeon', 'psc_frame6.png')
    # the folder mark of the boards: two peaks
    big = Image.new('L', (64 * SS, 64 * SS), 0)
    d = ImageDraw.Draw(big)
    pts = [(4, 50), (22, 22), (34, 38), (42, 28), (60, 50)]
    d.line([(x * SS, y * SS) for x, y in pts], fill=255, width=4 * SS, joint='curve')
    for x, y in (pts[0], pts[-1]):
        d.ellipse(((x - 2) * SS, (y - 2) * SS, (x + 2) * SS, (y + 2) * SS), fill=255)
    big = big.resize((64, 64), Image.LANCZOS)
    out = Image.new('RGBA', (64, 64), (255, 255, 255, 0))
    out.putalpha(big)
    save(out, 'aeon', 'icons', 'mountains.png')


# ------------------------------------------------------------------------------------------------------------ helpers
def img(x, y, w, h, tex, col='ffffffff', vis=None, aspect=None, border=None, bg=False, diffuse=None, extra=''):
    a = '<aspectratio>%s</aspectratio>' % aspect if aspect else ''
    b = ' border="%d"' % border if border else ''
    g = ' background="true"' if bg else ''
    f = ' diffuse="%s"' % diffuse if diffuse else ''
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s'
            '<texture%s%s%s colordiffuse="%s">%s</texture>%s%s</control>' % (x, y, w, h, a, b, g, f, col, tex, extra, v))


def lab(x, y, w, h, text, font, col='ffffffff', align='left', vis=None, aligny='center', extra=''):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align>'
            '<aligny>%s</aligny><font>%s</font><textcolor>%s</textcolor><label>%s</label>%s%s</control>'
            % (x, y, w, h, align, aligny, font, col, text, extra, v))


def group(body, vis=None, extra=''):
    v = '<visible>%s</visible>' % vis if vis else ''
    return '<control type="group">%s%s%s</control>' % (v, extra, body)


ART = '$VAR[AeonP_Art]'
SLOT = 'String.IsEqual(Window(Home).Property(aeon.psc.p%d),ListItem.FileNameAndPath)'


def card_art(x, y, w, h, fam, diffuse=None):
    """a Showcase card's picture: a folder's newest photo from the helper's slots (Kodi 22 draws picture folders as a
    2 x 2 collage), the collage only until the photo is known; a photo itself"""
    o = ''
    none = ' + '.join('!' + SLOT % k for k in range(8))
    for k in range(8):
        o += img(x, y, w, h, '$INFO[Window(Home).Property(aeon.psc.a%d)]' % k, aspect='scale', bg=True, diffuse=diffuse,
                 vis='ListItem.IsFolder + %s + %s' % (SLOT % k, fam), extra='<fadetime>200</fadetime>')
    o += img(x, y, w, h, ART, aspect='scale', bg=True, diffuse=diffuse, vis='[!ListItem.IsFolder | [%s]] + %s' % (none, fam))
    if diffuse:
        o = o.replace('<aspectratio>scale</aspectratio>', '<aspectratio scalediffuse="false">scale</aspectratio>')
    return o


def facts(cid):
    """date taken (else the file date) · resolution · size of a container's focused photo"""
    c = 'Container(%d).ListItem' % cid
    return ('$INFO[%s.PictureDatetime]$INFO[%s.PictureResolution,  ·  ,]$INFO[%s.Size,  ·  ,]' % (c, c, c),
            '$INFO[%s.Date]$INFO[%s.PictureResolution,  ·  ,]$INFO[%s.Size,  ·  ,]' % (c, c, c),
            '!String.IsEmpty(%s.PictureDatetime)' % c)


# ------------------------------------------------------------------------------------------------------------ the top
def band_aeon(title, sub, az=False, scroll=False):
    """the band as tall as the clock dock, flush with it: name, A-Z, the scroll bar (Aeon, Aeon Glass)"""
    o = img(0, 0, 1820, 108, 'common/white.png', 'lib_x_deep')
    o += lab(40, 0, 900, 104, '[UPPERCASE]%s  [B]%s[/B][/UPPERCASE]' % (title, sub), 'lb_ui_26')
    if az:
        x0 = 1820 - 34 * len(LETTERS)
        for i, c in enumerate(LETTERS):
            x = x0 + i * 34
            on = lit(c)
            o += img(x, 0, 34, 104, 'common/white.png', '$VAR[PSC_FocusFill]', vis=on)
            o += lab(x, 0, 34, 104, c, 'lb_ui_22_bold', '$VAR[PSC_FocusInk]', 'center', vis=on)
            o += lab(x, 0, 34, 104, c, 'lb_ui_22', 'ffffffff', 'center', vis='!%s + %s' % (on, has(c)))
            o += lab(x, 0, 34, 104, c, 'lb_ui_22', '52ffffff', 'center', vis='!%s + !%s' % (on, has(c)))
    if scroll:
        o += ranges(0, 104, 1820, 4, '1fffffff', 'ffededed')
    return o + '<include>Aeon_ClockBox_L</include>'


def band_fused(title, sub, az=False):
    """Fused Glass / Fusion: the name, the A-Z pill as tall as the clock pill, the clock pill"""
    o = ('<control type="grouplist"><left>98</left><top>40</top><width>520</width><height>64</height><orientation>horizontal</orientation>'
         '<itemgap>12</itemgap><usecontrolwidth>true</usecontrolwidth>'
         '<control type="label"><width>auto</width><height>64</height><aligny>center</aligny><font>lb_ui_28_bold</font>'
         '<textcolor>ffffffff</textcolor><label>%s</label></control>'
         '<control type="label"><width>auto</width><height>64</height><aligny>center</aligny><font>lb_ui_28</font>'
         '<textcolor>99ffffff</textcolor><label>%s</label></control></control>' % (title, sub))
    if az:
        w = 36 * len(LETTERS) + 16
        x0 = 1590 - 16 - w
        o += img(x0, 40, w, 64, 'fg/r32.png', 'b814161c', border=32)
        o += img(x0, 40, w, 64, 'fg/psc_edge28.png', '1fffffff', border=30)
        for i, c in enumerate(LETTERS):
            x = x0 + 8 + i * 36
            on = lit(c)
            o += img(x, 48, 36, 48, 'fg/psc_vpill.png', 'ffffffff', vis='%s + !$EXP[FGS]' % on)
            o += img(x, 48, 36, 48, 'fg/psc_vpill_ring.png', '$VAR[FGS_FocusTint]', vis='%s + $EXP[FGS]' % on)
            o += lab(x, 48, 36, 48, c, 'lb_small_20_bold', '$VAR[PSC_FocusInk]', 'center', vis=on)
            o += lab(x, 48, 36, 48, c, 'lb_small_20', 'ffffffff', 'center', vis='!%s + %s' % (on, has(c)))
            o += lab(x, 48, 36, 48, c, 'lb_small_20', '59ffffff', 'center', vis='!%s + !%s' % (on, has(c)))
    return o + '<include>Aeon_ClockBox_L</include>'


def lit(c):
    """the focused card's letter (its sort letter; '#' for digits and signs)"""
    sl = 'Container(540).ListItem.SortLetter'
    if c == '#':
        return '[!String.IsEmpty(%s) + ![%s]]' % (sl, ' | '.join('String.IsEqual(%s,%s)' % (sl, x) for x in LETTERS[1:]))
    return 'String.IsEqual(%s,%s)' % (sl, c)


def has(c):
    return 'String.Contains(Window(Home).Property(aeon.psc.letters),%s)' % c


def ranges(x, y, w, h, bg, fill, border=None, tex='common/white.png'):
    b = ' border="%d"' % border if border else ''
    return ('<control type="ranges"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texturebg%s colordiffuse="%s">%s</texturebg><lefttexture /><righttexture />'
            '<midtexture%s colordiffuse="%s">%s</midtexture><info>Window(Home).Property(aeon.psc.range)</info></control>'
            % (x, y, w, h, b, bg, tex, b, fill, tex))


# ------------------------------------------------------------------------------------------------------------ 540
def card_layout(focused):
    """one Showcase item, 940 x 868 (the card 860, the gap 80); Aeon frames start 4 lower (108, flush with the dock)"""
    o = ''
    # Aeon / Aeon Glass: the white frame, the picture, the veil
    o += img(0, 4, 860, 860, 'common/white.png', 'ffffffff' if focused else 'ffe9e9e9', vis=AE)
    o += card_art(10, 14, 840, 840, AE)
    o += img(10, 14, 840, 840, 'common/white.png', '80000000' if focused else '9e000000', vis=AE)
    # Fused Glass / Fusion: the rounded card, its shadow, a 1 px edge; the focused card ringed
    if focused:
        o += img(-40, -40, 940, 940, '$VAR[FG_Sh_sho28]', '8c000000', border=68, vis=FG)
    o += card_art(0, 0, 860, 860, FG, 'fg/m860x860.png')
    o += img(0, 0, 860, 860, 'fg/r28.png', '7a000000' if focused else '99000000', border=28, vis=FG)
    if focused:
        o += img(-3, -3, 866, 866, 'fg/ring28.png', 'ffffffff', border=31, vis=FG)
    else:
        o += img(0, 0, 860, 860, 'fg/psc_edge28.png', '24ffffff', border=30, vis=FG)
    if not focused:
        return o
    # a folder: its name large, the line from the helper, the mark and the count
    for fam, oy in ((AE, 4), (FG, 0)):
        fold = 'ListItem.IsFolder + %s' % fam
        o += lab(30, 334 + oy, 800, 120, '[UPPERCASE]$INFO[ListItem.Label][/UPPERCASE]', 'lb_display_84', 'ffffffff', 'center', vis=fold)
        o += img(412, 742 + oy, 36, 36, 'aeon/icons/mountains.png', 'ffffffff', vis=fold, aspect='keep')
        # a photo: its name and facts at the foot of the card
        pic = '!ListItem.IsFolder + %s' % fam
        o += lab(30, 700 + oy, 800, 44, '$INFO[ListItem.Label]', 'lb_ui_30_semibold', 'ffffffff', 'center', vis=pic)
        o += lab(30, 748 + oy, 800, 36, '$INFO[ListItem.PictureDatetime]$INFO[ListItem.PictureResolution,  ·  ,]', 'lb_ui_24',
                 'd9ffffff', 'center', vis='%s + !String.IsEmpty(ListItem.PictureDatetime)' % pic)
        o += lab(30, 748 + oy, 800, 36, '$INFO[ListItem.Date]$INFO[ListItem.Size,  ·  ,]', 'lb_ui_24',
                 'd9ffffff', 'center', vis='%s + String.IsEmpty(ListItem.PictureDatetime)' % pic)
    return o


def view_540():
    o = ['<control type="group"><visible>Control.IsVisible(540)</visible><include>Anim_VisibleFade</include>']
    # the ground: black (Aeon); Fused: the focused picture blurred (helper blurcache) under a dark veil
    o.append(img(0, 0, 1920, 1080, 'common/white.png', 'ff000000', vis=AE))
    o.append(img(0, 0, 1920, 1080, 'common/white.png', 'ff0d0c12', vis=FG))
    o.append(img(0, 0, 1920, 1080, '$INFO[Window(Home).Property(aeon.blur)]', '8cffffff', aspect='stretch', vis=FG,
                 extra='<fadetime>300</fadetime>'))
    o.append(img(0, 0, 1920, 1080, 'common/white.png', '73080810', vis=FG))
    o.append('</control>')
    o.append('<control type="fixedlist" id="540"><left>-410</left><top>104</top><width>2820</width><height>868</height>'
             '<orientation>horizontal</orientation><focusposition>1</focusposition><movement>0</movement>'
             '<scrolltime tween="cubic" easing="out">320</scrolltime>%s<ondown>noop</ondown>'
             '<viewtype label="31138">biginfo</viewtype><visible>Container.HasFolders</visible>'
             '<itemlayout width="940" height="868">%s</itemlayout><focusedlayout width="940" height="868">%s</focusedlayout></control>'
             % (UP, card_layout(False), card_layout(True)))
    # the focused card's line and count from the helper: fixed labels over the card (the list keeps the focused card at
    # 530; a list item's labels are not redrawn when a window property changes), hidden while the cards slide
    mine = ('Container(540).ListItem.IsFolder + !Container(540).Scrolling + '
            'String.IsEqual(Window(Home).Property(aeon.psc.path),Container(540).ListItem.FileNameAndPath)')
    for fam, oy in ((AE, 4), (FG, 0)):
        o.append(group(lab(560, 794 + oy, 800, 40, '$INFO[Window(Home).Property(aeon.psc.line)]', 'lb_ui_28', 'e0ffffff', 'center') +
                       lab(560, 884 + oy, 800, 36, '$INFO[Window(Home).Property(aeon.psc.n)]', 'lb_ui_25_bold', 'ffffffff', 'center'),
                       '%s + %s' % (mine, fam), '<include>Anim_VisibleFade</include>'))
    top = group(band_aeon('$LOCALIZE[1]', '$LOCALIZE[31138]', az=True, scroll=True), AE) + \
        group(band_fused('$LOCALIZE[1]', '$LOCALIZE[31138]', az=True), FG)
    pos = '$INFO[Container(540).CurrentItem]$INFO[Container(540).NumItems, / ,]'
    foot = (lab(0, 996, 1920, 30, pos, 'lb_small_20', '8cffffff', 'center', vis=AE) +
            lab(0, 1026, 1920, 30, S(32859), 'lb_small_20', '73ffffff', 'center', vis=AE) +
            ranges(480, 1004, 960, 8, '29ffffff', 'ffffffff', 4, 'fg/pill8.png').replace('<control type="ranges">', '<control type="ranges"><visible>%s</visible>' % FG) +
            lab(0, 1026, 1920, 30, '%s   ·   %s' % (pos, S(32859)), 'lb_small_20', '80ffffff', 'center', vis=FG))
    o.append(group(top + foot, 'Control.IsVisible(540)'))
    return '\n'.join(o)


# ------------------------------------------------------------------------------------------------------------ 541 wall
def wall_layout(focused):
    o = ''
    # Aeon: flush 16:9 tiles
    o += img(0, 0, 455, 256, 'common/white.png', 'ff0c0c0e', vis=AE)
    o += img(0, 0, 455, 256, ART, aspect='scale', bg=True, vis=AE)
    # Fused: rounded tiles, 12 px apart
    o += img(6, 6, 438, 240, 'fg/r16.png', 'ff101114', border=16, vis=FG)
    o += img(6, 6, 438, 240, ART, bg=True, diffuse='fg/m438x240.png', vis=FG).replace(
        '<width>438</width><height>240</height>', '<width>438</width><height>240</height><aspectratio scalediffuse="false">scale</aspectratio>')
    for fam, x, y, w in ((AE, 0, 0, 455), (FG, 6, 6, 438)):
        o += lab(x + 16, y + 190 if fam == AE else y + 174, w - 32, 50, '$INFO[ListItem.Label]', 'lb_ui_24_semibold', 'ffffffff',
                 vis='ListItem.IsFolder + %s' % fam, extra='<shadowcolor>cc000000</shadowcolor>')
    if focused:
        o += img(0, 0, 455, 256, 'aeon/psc_frame6.png', 'ffffffff', border=6, vis=AE + ' + Control.HasFocus(541)')
        o += img(3, 3, 444, 246, 'fg/ring16.png', '$VAR[FGS_FocusTint]', border=19, vis=FG + ' + Control.HasFocus(541)')
    return o


def view_541():
    vis = '!Container.HasFolders + %s' % WALL
    o = ['<control type="group"><visible>Control.IsVisible(541)</visible><include>Anim_VisibleFade</include>',
         img(0, 0, 1920, 1080, 'common/white.png', 'ff000000', vis=AE),
         img(0, 0, 1920, 1080, 'common/white.png', 'ff0d0c12', vis=FG),
         '</control>']
    o.append('<control type="panel" id="541"><left>0</left><top>108</top><width>1820</width><height>768</height>'
             '<orientation>vertical</orientation><scrolltime tween="cubic" easing="out">240</scrolltime>%s<onleft>noop</onleft>'
             '<onright>noop</onright><ondown>noop</ondown><viewtype label="31138">biginfo</viewtype><visible>%s</visible>'
             '<animation effect="slide" end="60,20" time="0" condition="%s">Conditional</animation>'
             '<animation effect="zoom" end="98.9,98.4" center="0,0" time="0" condition="%s">Conditional</animation>'
             '<itemlayout width="455" height="256">%s</itemlayout><focusedlayout width="455" height="256">%s</focusedlayout></control>'
             % (UP, vis, FG, FG, wall_layout(False), wall_layout(True)))
    sub = '$VAR[PSC_WallSub]'
    a, b, c = facts(541)
    kick = '[UPPERCASE]$INFO[Container(541).CurrentItem]$INFO[Container(541).NumItems, %s ,]  ·  $LOCALIZE[1] / $INFO[Container.FolderName][/UPPERCASE]' % S(32285)
    # Aeon: the column beside the wall (mark and count), the foot band, the gold box
    ae = (img(1820, 108, 100, 768, 'common/white.png', 'lib_x_deep') +
          img(1852, 452, 36, 36, 'aeon/icons/mountains.png', 'ffffffff', aspect='keep') +
          lab(1820, 494, 100, 36, '$INFO[Container(541).NumItems]', 'lb_ui_25_bold', 'ffffffff', 'center') +
          img(0, 876, 1920, 204, 'common/white.png', 'lib_x_deep') +
          ranges(0, 876, 1820, 4, '1fffffff', 'ffededed') +
          lab(40, 904, 1100, 28, kick, 'lb_cap_16', '8cffffff') +
          lab(40, 934, 1100, 52, '$INFO[Container(541).ListItem.Label]', 'lb_ui_30_semibold', 'ffffffff') +
          lab(40, 988, 1100, 34, a, 'lb_ui_22', 'bfffffff', vis=c) +
          lab(40, 988, 1100, 34, b, 'lb_ui_22', 'bfffffff', vis='!' + c) +
          lab(1100, 966, 700, 30, S(32860), 'lb_small_20', '80ffffff', 'right') +
          img(1820, 876, 100, 204, 'common/white.png', '$VAR[Aeon_BoxCol]') +
          img(1853, 961, 34, 34, 'aeon/icons/play.png', 'ffffffff', aspect='keep'))
    fg = (img(20, 864, 1880, 236, '$VAR[FG_Sh_sho28]', '73000000', border=68) +
          img(60, 904, 1800, 152, 'fg/r28.png', '$VAR[FG_Frost]', border=28) +
          img(60, 904, 1800, 152, 'fg/psc_edge28.png', '$VAR[FG_Edge]', border=30) +
          lab(100, 920, 1200, 28, kick, 'lb_cap_16', '8cffffff') +
          lab(100, 948, 1200, 52, '$INFO[Container(541).ListItem.Label]', 'lb_ui_30_semibold', 'ffffffff') +
          lab(100, 1000, 1200, 34, a, 'lb_ui_22', 'bfffffff', vis=c) +
          lab(100, 1000, 1200, 34, b, 'lb_ui_22', 'bfffffff', vis='!' + c) +
          img(1752, 934, 36, 36, 'aeon/icons/mountains.png', 'ffffffff', aspect='keep') +
          lab(1700, 974, 140, 36, '$INFO[Container(541).NumItems]', 'lb_ui_25_bold', 'ffffffff', 'center') +
          lab(1100, 1012, 560, 30, S(32860), 'lb_small_20', '80ffffff', 'right'))
    top_ae = band_aeon('$INFO[Container.FolderName]', sub)
    top_fg = band_fused('$INFO[Container.FolderName]', sub)
    o.append(group(group(top_ae + ae, AE) + group(top_fg + fg, FG), 'Control.IsVisible(541)'))
    return '\n'.join(o)


# ------------------------------------------------------------------------------------------------------------ 542 film
def film_layout(focused):
    o = ''
    o += img(0, 0, 288, 162, 'common/white.png', 'ff0c0c0e', vis=AE)
    o += img(0, 0, 288, 162, ART, aspect='scale', bg=True, vis=AE)
    o += img(6, 8, 276, 155, ART, bg=True, diffuse='fg/m276x155.png', vis=FG).replace(
        '<height>155</height>', '<height>155</height><aspectratio scalediffuse="false">scale</aspectratio>')
    if focused:
        o += img(0, 0, 288, 162, 'aeon/psc_frame6.png', 'ffffffff', border=6, vis=AE + ' + Control.HasFocus(542)')
        o += img(3, 5, 282, 161, 'fg/ring16.png', '$VAR[FGS_FocusTint]', border=19, vis=FG + ' + Control.HasFocus(542)')
    else:
        o += img(0, 0, 288, 162, 'common/white.png', '73000000', vis=AE)
        o += img(6, 8, 276, 155, 'fg/r16.png', '73000000', border=16, vis=FG)
    return o


def view_542():
    vis = '!Container.HasFolders + %s' % FILM
    c5 = 'Container(542).ListItem'
    big = '$INFO[%s.Art(thumb)]' % c5
    o = ['<control type="group"><visible>Control.IsVisible(542)</visible><include>Anim_VisibleFade</include>',
         img(0, 0, 1920, 1080, 'common/white.png', 'ff000000', vis=AE),
         img(0, 0, 1920, 1080, 'common/white.png', 'ff0d0c12', vis=FG),
         # the photo in focus, whole
         img(0, 108, 1440, 810, '$VAR[PSC_FilmArt]', aspect='keep', bg=True, vis=AE, extra='<fadetime>200</fadetime>'),
         img(60, 128, 1320, 742, 'fg/r28.png', 'ff101114', border=28, vis=FG),
         img(60, 128, 1320, 742, '$VAR[PSC_FilmArt]', bg=True, diffuse='fg/m1320x742.png', vis=FG,
             extra='<fadetime>200</fadetime>').replace('<height>742</height><texture', '<height>742</height><aspectratio scalediffuse="false">scale</aspectratio><texture', 1),
         '</control>']
    o.append('<control type="fixedlist" id="542"><left>-144</left><top>918</top><width>2016</width><height>162</height>'
             '<orientation>horizontal</orientation><focusposition>3</focusposition><movement>0</movement>'
             '<scrolltime tween="cubic" easing="out">240</scrolltime>%s<ondown>noop</ondown>'
             '<viewtype label="31138">biginfo</viewtype><visible>%s</visible>'
             '<animation effect="slide" end="0,-22" time="0" condition="%s">Conditional</animation>'
             '<itemlayout width="288" height="162">%s</itemlayout><focusedlayout width="288" height="162">%s</focusedlayout></control>'
             % (UP, vis, FG, film_layout(False), film_layout(True)))
    a, b, c = facts(542)
    rows = [(S(32380), '$INFO[%s.PictureDatetime]' % c5, '$INFO[%s.Date]' % c5),
            (S(32379), '$INFO[%s.PictureResolution,,  ·  ]$INFO[%s.Size]' % (c5, c5), None),
            (S(32862), '$INFO[%s.PictureCamMake]$INFO[%s.PictureCamModel, ,]$INFO[%s.PictureFocalLen,  ·  ,]' % (c5, c5, c5), None),
            (S(32863), '$INFO[%s.PictureExpTime]$INFO[%s.PictureAperture,  ·  f/,]$INFO[%s.PictureISO,  ·  ISO ,]' % (c5, c5, c5), None),
            ('$LOCALIZE[31992]', '$LOCALIZE[1] / $INFO[Container.FolderName]', None)]
    sub = '[UPPERCASE]$INFO[Container(542).CurrentItem]$INFO[Container(542).NumItems, %s ,][/UPPERCASE]' % S(32285)

    def panel(x, y, w, hh, pad, rowh, fam):
        p = ''
        p += lab(x + pad, y + 40, w - 2 * pad, 24, '[UPPERCASE]%s[/UPPERCASE]' % S(32632), 'lb_cap_16',
                 'b3ffffff' if fam == AE else '99ffffff')
        p += lab(x + pad, y + 66, w - 2 * pad, 50, '$INFO[%s.Label]' % c5, 'lb_ui_30_semibold', 'ffffffff')
        for i, (k, v, alt) in enumerate(rows):
            ry = y + hh + i * rowh
            p += lab(x + pad, ry + 18, w - 2 * pad, 24, '[UPPERCASE]%s[/UPPERCASE]' % k, 'lb_cap_16', '80ffffff')
            if alt:
                p += lab(x + pad, ry + 44, w - 2 * pad, 36, v, 'lb_ui_24', 'ffffffff', vis='!String.IsEmpty(%s.PictureDatetime)' % c5)
                p += lab(x + pad, ry + 44, w - 2 * pad, 36, alt, 'lb_ui_24', 'ffffffff', vis='String.IsEmpty(%s.PictureDatetime)' % c5)
            else:
                p += lab(x + pad, ry + 44, w - 2 * pad, 36, v, 'lb_ui_24', 'ffffffff')
            p += img(x, ry + rowh - 1, w, 1, 'common/white.png', '14ffffff')
        return p

    ae = (band_aeon('$INFO[Container.FolderName]', sub) + ranges(0, 104, 1820, 4, '1fffffff', 'ffededed') +
          img(1440, 108, 480, 810, 'common/white.png', 'lib_x_deep') +
          img(1440, 108, 480, 150, 'common/white.png', '$VAR[Aeon_BoxCol]') +
          panel(1440, 108, 480, 150, 36, 96, AE) +
          lab(1440, 838, 480, 80, S(32861), 'lb_small_20', '80ffffff', 'center') +
          img(1872, 918, 48, 162, 'common/white.png', 'lib_x_deep') +
          img(1884, 987, 24, 24, 'aeon/icons/chevron_right.png', 'ffffffff', aspect='keep', vis='Container(542).HasNext'))
    fg = (band_fused('$INFO[Container.FolderName]', sub) +
          img(1364, 88, 536, 822, '$VAR[FG_Sh_sho28]', '73000000', border=68) +
          img(1404, 128, 456, 742, 'fg/r28.png', '$VAR[FG_Frost]', border=28) +
          img(1404, 128, 456, 742, 'fg/psc_edge28.png', '$VAR[FG_Edge]', border=30) +
          panel(1404, 128, 456, 150, 32, 92, FG) +
          lab(1404, 790, 456, 60, S(32861), 'lb_small_20', '80ffffff', 'center'))
    o.append(group(group(ae, AE) + group(fg, FG), 'Control.IsVisible(542)'))
    return '\n'.join(o)


# ------------------------------------------------------------------------------------------------------------ 543 mosaic
def mosaic_layout(focused):
    o = ''
    common = '<aspectratio aligny="center">keep</aspectratio>'
    if focused:
        frame = ('<bordertexture border="6" colordiffuse="ffffffff">aeon/psc_frame6.png</bordertexture><bordersize>6</bordersize>')
        o += ('<control type="group"><animation effect="zoom" start="100" end="106" center="293,146" time="200" tween="cubic" easing="out" '
              'reversible="false" condition="Control.HasFocus(543)">Conditional</animation>')
        o += ('<control type="image"><left>8</left><top>8</top><width>570</width><height>276</height>%s<texture background="true">%s</texture>'
              '%s<visible>%s + Control.HasFocus(543)</visible></control>' % (common, ART, frame, AE))
        o += ('<control type="image"><left>8</left><top>8</top><width>570</width><height>276</height>%s<texture background="true">%s</texture>'
              '<visible>%s + !Control.HasFocus(543)</visible></control>' % (common, ART, AE))
        o += ('<control type="image"><left>8</left><top>8</top><width>570</width><height>276</height>%s'
              '<texture background="true" diffuse="fg/m570x320.png">%s</texture>'
              '<bordertexture border="19" colordiffuse="$VAR[FGS_FocusTint]">fg/ring16.png</bordertexture><bordersize>3</bordersize>'
              '<visible>%s + Control.HasFocus(543)</visible></control>' % (common, ART, FG))
        o += ('<control type="image"><left>8</left><top>8</top><width>570</width><height>276</height>%s'
              '<texture background="true" diffuse="fg/m570x320.png">%s</texture><visible>%s + !Control.HasFocus(543)</visible></control>'
              % (common, ART, FG))
        # the name's fade under a 16:9 photo (490 of the cell's 570; Kodi gives no size of a kept-aspect picture)
        o += img(48, 156, 490, 128, 'aeon/fade_bottom_150.png', 'd9000000', vis='Control.HasFocus(543) + ' + AE)
        o += img(48, 156, 490, 128, 'aeon/fade_bottom_150.png', 'd9000000', vis='Control.HasFocus(543) + ' + FG,
                 diffuse='fg/rbot16_490x128.png')
        o += lab(8, 218, 570, 34, '$INFO[ListItem.Label]', 'lb_ui_24_semibold', 'ffffffff', 'center',
                 extra='<shadowcolor>e6000000</shadowcolor>', vis='Control.HasFocus(543)')
        o += lab(8, 248, 570, 28, '$INFO[ListItem.PictureDatetime]', 'lb_small_20', 'd9ffffff', 'center',
                 extra='<shadowcolor>e6000000</shadowcolor>', vis='Control.HasFocus(543)')
        o += '</control>'
    else:
        o += ('<control type="image"><left>8</left><top>8</top><width>570</width><height>276</height>%s<texture background="true" colordiffuse="b3ffffff">%s</texture>'
              '<visible>%s</visible></control>' % (common, ART, AE))
        o += ('<control type="image"><left>8</left><top>8</top><width>570</width><height>276</height>%s'
              '<texture background="true" diffuse="fg/m570x320.png" colordiffuse="b3ffffff">%s</texture><visible>%s</visible></control>'
              % (common, ART, FG))
    o += lab(8, 230, 570, 40, '$INFO[ListItem.Label]', 'lb_ui_24_semibold', 'ffffffff', 'center',
             extra='<shadowcolor>e6000000</shadowcolor>', vis='ListItem.IsFolder')
    return o


def view_543():
    vis = '!Container.HasFolders + %s' % MOSAIC
    o = ['<control type="group"><visible>Control.IsVisible(543)</visible><include>Anim_VisibleFade</include>',
         img(0, 0, 1920, 1080, 'common/white.png', 'ff08080a'),
         img(0, 0, 1920, 1080, '$INFO[Window(Home).Property(aeon.blur)]', '59ffffff', aspect='stretch',
             extra='<fadetime>300</fadetime>'),
         img(0, 0, 1920, 1080, 'common/white.png', '4d08080a'),
         '</control>']
    o.append('<control type="panel" id="543"><left>81</left><top>128</top><width>1758</width><height>876</height>'
             '<orientation>vertical</orientation><scrolltime tween="cubic" easing="out">240</scrolltime>%s<onleft>noop</onleft>'
             '<onright>noop</onright><ondown>noop</ondown><viewtype label="31138">biginfo</viewtype><visible>%s</visible>'
             '<itemlayout width="586" height="292">%s</itemlayout><focusedlayout width="586" height="292">%s</focusedlayout></control>'
             % (UP, vis, mosaic_layout(False), mosaic_layout(True)))
    sub = '$LOCALIZE[32452]'.replace('$LOCALIZE[32452]', S(32452))
    pos = '$INFO[Container(543).CurrentItem]$INFO[Container(543).NumItems, / ,]'
    ae = (band_aeon('$INFO[Container.FolderName]', sub) + ranges(0, 104, 1820, 4, '1fffffff', 'ffededed') +
          lab(0, 1030, 1920, 30, '%s   ·   %s' % (pos, S(32860)), 'lb_small_20', '80ffffff', 'center'))
    fg = (band_fused('$INFO[Container.FolderName]', sub) +
          lab(0, 1030, 1920, 30, '%s   ·   %s' % (pos, S(32860)), 'lb_small_20', '80ffffff', 'center'))
    o.append(group(group(ae, AE) + group(fg, FG), 'Control.IsVisible(543)'))
    return '\n'.join(o)


# ------------------------------------------------------------------------------------------------------------ files
VARS = '''	<!-- the lit letter / the focused letter's ink: white in Aeon, frosted in Aeon Glass, white in Fused Glass, a ring and white
	     ink in Fusion (its ink is white: never on a white fill) -->
	<variable name="PSC_FocusFill"><value condition="$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]">4affffff</value><value>ffededed</value></variable>
	<variable name="PSC_FocusInk"><value condition="$EXP[FGS] | [$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]]">ffffffff</value><value>ff111114</value></variable>
	<variable name="PSC_WallSub"><value condition="Integer.IsEqual(Container(541).NumItems,1)">1 %s</value><value>$INFO[Container(541).NumItems,, %s]</value></variable>
	<variable name="PSC_FilmArt"><value condition="!String.IsEmpty(Container(542).ListItem.FileNameAndPath) + !Container(542).ListItem.IsFolder">$INFO[Container(542).ListItem.FileNameAndPath]</value><value>$INFO[Container(542).ListItem.Art(thumb)]</value></variable>
	<!-- the backdrop the helper blurs (blurcache: FG_BlurSrc): the Showcase's focused card, the Mosaic's photo -->
	<variable name="PSC_BlurSrc"><value condition="Control.IsVisible(543)">$INFO[Container(543).ListItem.Art(thumb)]</value><value condition="Container(540).ListItem.IsFolder + String.IsEqual(Window(Home).Property(aeon.psc.artpath),Container(540).ListItem.FileNameAndPath)">$INFO[Window(Home).Property(aeon.psc.art)]</value><value condition="false">$INFO[Container(543).ListItem.Art(thumb)]</value><value condition="!String.IsEmpty(Container(540).ListItem.Art(thumb))">$INFO[Container(540).ListItem.Art(thumb)]</value><value>$INFO[Container(540).ListItem.Icon]</value></variable>
''' % (S(32632), S(32631))


def includes():
    body = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<!-- GENERATED by _src/picshow_0570.py (0.57.0): Pictures > Showcase (540) and its folder views, Photo wall (541),',
            '     Film strip (542), Mosaic (543), after the approved Aeon 2 ideas boards (round 2). One view type (biginfo):',
            '     Kodi takes the visible one of the four. -->',
            '<includes>', VARS,
            '\t<include name="PSC_Views">', view_540(), view_541(), view_542(), view_543(), '\t</include>',
            '</includes>', '']
    p = os.path.join(D, 'Includes_Aeon_Showcase.xml')
    io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(body))
    import xml.etree.ElementTree as ET
    ET.parse(p)


def once(s, old, new, label):
    if new in s:
        return s
    assert s.count(old) == 1, (label, s.count(old))
    return s.replace(old, new)


def patch():
    p = os.path.join(D, 'MyPics.xml')
    s = io.open(p, encoding='utf-8').read()
    s = s.replace('<views>519,516,50</views>', '<views>519,516,50,540,541,542,543</views>')
    s = once(s, '\t\t<include>Aeon_516_View</include>\n',
             '\t\t<include>Aeon_516_View</include>\n\t\t<include>PSC_Views</include><!-- 0.57.0 Showcase -->\n', 'mypics')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

    p = os.path.join(D, 'Includes.xml')
    s = io.open(p, encoding='utf-8').read()
    s = once(s, '\t<include file="Includes_Aeon_Pics.xml"/>\n',
             '\t<include file="Includes_Aeon_Pics.xml"/>\n\t<include file="Includes_Aeon_Showcase.xml"/>\n', 'includes')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

    # the backdrop the helper blurs
    for name in os.listdir(D):
        q = os.path.join(D, name)
        s = io.open(q, encoding='utf-8').read()
        if '<variable name="FG_BlurSrc">' in s:
            s = once(s, '\t<variable name="FG_BlurSrc">\n',
                     '\t<variable name="FG_BlurSrc">\n\t\t<value condition="Window.IsActive(pictures)">$VAR[PSC_BlurSrc]</value><!-- 0.57.0 -->\n', 'blur')
            io.open(q, 'w', encoding='utf-8', newline='\n').write(s)

    # the side strip in Pictures: Slideshow (this folder) and the Showcase's folder view
    p = os.path.join(D, 'Includes_LibraryPanel.xml')
    s = io.open(p, encoding='utf-8').read()
    anchor = '\t\t\t\t\t<item>\n\t\t\t\t\t\t<label>$LOCALIZE[31302]</label>\n'
    items = ('\t\t\t\t\t<!-- 0.57.0 Pictures: a slideshow of the folder, the Showcase\'s folder view -->\n'
             '\t\t\t\t\t<item>\n\t\t\t\t\t\t<label>$LOCALIZE[31520]</label>\n\t\t\t\t\t\t<label2>%s</label2>\n'
             '\t\t\t\t\t\t<icon>aeon/icons/play.png</icon>\n\t\t\t\t\t\t<onclick>Dialog.Close(1160,true)</onclick>\n'
             '\t\t\t\t\t\t<onclick>SlideShow($INFO[Container.FolderPath])</onclick>\n'
             '\t\t\t\t\t\t<visible>String.IsEmpty(Window(Home).Property(aeon.libmode)) + Window.IsActive(pictures) + !String.IsEmpty(Container.FolderPath)</visible>\n'
             '\t\t\t\t\t</item>\n'
             '\t\t\t\t\t<item>\n\t\t\t\t\t\t<label>%s</label>\n\t\t\t\t\t\t<label2>$VAR[PSC_FolderViewName]</label2>\n'
             '\t\t\t\t\t\t<icon>aeon/icons/image.png</icon>\n\t\t\t\t\t\t<onclick>Dialog.Close(1160,true)</onclick>\n'
             '\t\t\t\t\t\t<onclick condition="Control.IsVisible(541)">Skin.SetString(aeon.picfolder,film)</onclick>\n'
             '\t\t\t\t\t\t<onclick condition="Control.IsVisible(541)">Container.SetViewMode(542)</onclick>\n'
             '\t\t\t\t\t\t<onclick condition="Control.IsVisible(542)">Skin.SetString(aeon.picfolder,mosaic)</onclick>\n'
             '\t\t\t\t\t\t<onclick condition="Control.IsVisible(542)">Container.SetViewMode(543)</onclick>\n'
             '\t\t\t\t\t\t<onclick condition="Control.IsVisible(543)">Skin.Reset(aeon.picfolder)</onclick>\n'
             '\t\t\t\t\t\t<onclick condition="Control.IsVisible(543)">Container.SetViewMode(541)</onclick>\n'
             '\t\t\t\t\t\t<visible>String.IsEmpty(Window(Home).Property(aeon.libmode)) + Window.IsActive(pictures) + [Control.IsVisible(541) | Control.IsVisible(542) | Control.IsVisible(543)]</visible>\n'
             '\t\t\t\t\t</item>\n' % (S(32864), S(32853)))
    if '0.57.0 Pictures' not in s:
        assert s.count(anchor) == 1, s.count(anchor)
        s = s.replace(anchor, items + anchor)
    if 'PSC_FolderViewName' not in s.split('<include name="LibPanel_Items">')[0]:
        s = s.replace('\t<include name="LibPanel_Items">',
                      '\t<variable name="PSC_FolderViewName"><value condition="%s">%s</value><value condition="%s">%s</value><value>%s</value></variable>\n'
                      '\t<include name="LibPanel_Items">' % (FILM, S(32855), MOSAIC, S(32452), S(32854)), 1)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


def row():
    """Skin settings > Libraries: Showcase folder view  Photo wall | Film strip | Mosaic (row 9509, after Library options)"""
    import settings_rows as sr
    p = os.path.join(D, 'SkinSettings.xml')
    t = io.open(p, encoding='utf-8').read()
    if 'id="9509"' not in t:
        item = sr.clone(t, 9703, 9509).replace('aeon.plotline', 'aeon.picfolder')
        item = re.sub(r'aeon\.picfolder\),plot\)', 'aeon.picfolder),wall)', item)
        item = re.sub(r'aeon\.picfolder\),tagline\)', 'aeon.picfolder),film)', item)
        item = re.sub(r'aeon\.picfolder\),both\)', 'aeon.picfolder),mosaic)', item)
        item = item.replace('aeon.picfolder,plot)', 'aeon.picfolder,wall)').replace('aeon.picfolder,tagline)', 'aeon.picfolder,film)') \
            .replace('aeon.picfolder,both)', 'aeon.picfolder,mosaic)')
        item = item.replace('$LOCALIZE[31772]', S(32853)).replace('$LOCALIZE[31690]', S(32854)) \
            .replace('$LOCALIZE[31691]', S(32855)).replace('$LOCALIZE[21475]', S(32452)) \
            .replace('aeon/icons/subtitles.png', 'aeon/icons/image.png')
        assert 'plotline' not in item and 'tagline' not in item, re.findall(r'.{60}(?:plotline|tagline).{40}', item)[:3]
        t = sr.insert_after(t, 9547, item)
        t = sr.renav(t, 9777)
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
    q = os.path.join(D, 'Includes_Settings.xml')
    s = io.open(q, encoding='utf-8').read()
    if 'Control.HasFocus(9509)' not in s:
        s = sr.add_help(s, 9509, 32856)
        io.open(q, 'w', encoding='utf-8', newline='\n').write(s)


if __name__ == '__main__':
    os.chdir(SKIN)
    textures()
    includes()
    patch()
    row()
    print('picshow: views 540-543, row 9509')
