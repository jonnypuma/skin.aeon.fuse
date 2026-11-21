# -*- coding: utf-8 -*-
"""0.56.56 the user's canvas notes of 2026-11-21 (third round), in one pass:
  1 Aeon Glass menus: the rounded corner pieces (aeon/cat_tl380(w), lvl_bl380(w), mask_bl360x70 - drawn only in Aeon
    Glass) are square ("corners are rounded here and probably in other menu windows"); originals kept as *_round.png
  2 Aeon Glass: the selected-but-unfocused row (Dlg_RowFocusGrey) loses its 3 px white edge - frost only
  3 Fused Glass guide: a white focus bar with dark ink, no gold ring ("white focus bar"); Fusion unchanged
  4 Fused Glass guide: the weekday chips of Fusion (FGS_GuideDays) ("add weekdays like in fusion")
  5 Fused Glass file manager: the left / right arrow between the two lists ("left/right arrows")
  6 the header rule (y 168) off in the media windows (Programs, Favourites, Pictures ...) and Add-ons
    ("remove horizontal line, seen between boxes"); AG_TopBar_L gets the rule param AG_TopBar has
  7 the card fade (gradient) at the foot of those windows only in Fused Glass ("different panel ... has a gradient")
  8 Aeon / Aeon Glass: the art beside the list card aligns right, so square icons meet the card too ("remove gap")
  9 Aeon Glass Add-ons: Aeon's framed icon flush with the list card instead of the generic detail ("remove gap")
 10 Aeon Weather: the two cards flush, in two shades ("remove gaps between boxes, different colored boxes")
 11 Fusion context menu: the poster rounded ("we use rounded artwork with Fusion")
 12 Fused Glass Favourites / Programs: the art rounded ("shall have rounded corners on artwork", "rounded corners on icon")
Repeatable."""
import io
import os
import re

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = os.path.join(ROOT, '1080i')
M = os.path.join(ROOT, 'media')


def rd(name):
    return io.open(os.path.join(D, name), encoding='utf-8').read()


def wr(name, s, old):
    if s != old:
        io.open(os.path.join(D, name), 'w', encoding='utf-8', newline='\n').write(s)
        print('round3:', name)


def once(s, old, new, what):
    if new in s:
        return s
    if s.count(old) < 1:
        raise SystemExit('round3: anchor %s' % what)
    return s.replace(old, new, 1)


# 1 ------------------------------------------------------------------ square corner pieces
def textures():
    for n in ('aeon/cat_tl380', 'aeon/cat_tl380w', 'aeon/lvl_bl380', 'aeon/lvl_bl380w', 'aeon/mask_bl360x70'):
        p = os.path.join(M, n + '.png')
        keep = os.path.join(M, n + '_round.png')
        if not os.path.exists(keep):
            Image.open(p).save(keep)
        im = Image.open(keep).convert('RGBA')
        w, h = im.size
        cx, cy = w // 2, h // 2
        r, g, b, a = im.getpixel((cx, cy))
        Image.new('RGBA', (w, h), (r, g, b, a)).save(p)


def mask(w, h, rad):
    p = os.path.join(M, 'fg', 'm%dx%d.png' % (w, h))
    if os.path.exists(p):
        return
    s = 4
    big = Image.new('L', (w * s, h * s), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * s - 1, h * s - 1), rad * s, fill=255)
    a = big.resize((w, h), Image.LANCZOS)
    im = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    im.putalpha(a)
    im.save(p)


# 2 3 4 ... -------------------------------------------------------------- xml
def dialogs():
    s = o = rd('Includes_Dialogs.xml')
    i = s.index('<include name="Dlg_RowFocusGrey">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    old = '<visible>[!Control.HasFocus($PARAM[list_id])] + !$EXP[Aeon_Fused] + !$EXP[Aeon_FGlass]</visible>'
    new = '<visible>[!Control.HasFocus($PARAM[list_id])] + !$EXP[Aeon_Fused] + !$EXP[Aeon_FGlass] + !Skin.HasSetting(aeon.vglass)</visible>'
    b = once(b, old, new, 'parent edge')
    wr('Includes_Dialogs.xml', s[:i] + b + s[j:], o)


def fused():
    s = o = rd('Includes_Fused.xml')
    # 3 the Fused Glass guide's focused cell
    if '<variable name="FGE_Bar">' not in s:
        i = s.index('<include name="Misc_EPGLayouts_fg">')
        j = s.index('\n\t</include>', i)
        b = s[i:j]
        k = b.index('<focusedlayout')
        e = b.index('</focusedlayout>', k)
        f = b[k:e]
        f = f.replace('<texture border="12" colordiffuse="33ffffff">fg/r12.png</texture>',
                      '<texture border="12" colordiffuse="$VAR[FGE_Bar]">fg/r12.png</texture>', 1)
        ring = '<texture border="15" colordiffuse="fg_mark">fg/ring12.png</texture>'
        assert ring in f
        f = f.replace(ring, ring + '<visible>$EXP[FGS]</visible>', 1)
        f = f.replace('<textcolor>ffffffff</textcolor>', '<textcolor>$VAR[FGE_Ink]</textcolor>')
        f = f.replace('<textcolor>ccffffff</textcolor>', '<textcolor>$VAR[FGE_Ink2]</textcolor>')
        b = b[:k] + f + b[e:]
        on = '!$EXP[FGS] + Control.HasFocus(50)'
        defs = ('\t<!-- 0.56.56 round3: the Fused Glass guide cell, a white bar with dark ink (Fusion keeps its frost + ring) -->\n'
                '\t<variable name="FGE_Bar"><value condition="$EXP[FGS]">33ffffff</value><value>ffffffff</value></variable>\n'
                '\t<variable name="FGE_Ink"><value condition="%s">ff0b0d11</value><value>ffffffff</value></variable>\n'
                '\t<variable name="FGE_Ink2"><value condition="%s">b30b0d11</value><value>ccffffff</value></variable>\n' % (on, on))
        s = s[:i] + b + s[j:]
        line = s.rfind('\n', 0, i) + 1
        s = s[:line] + defs + s[line:]
    # 11 the Fusion context menu's poster, rounded
    old = '<left>450</left><top>181</top><width>324</width><height>486</height><aspectratio align="right" aligny="top">keep</aspectratio><texture background="true">$VAR[FGS_CtxArt]</texture>'
    new = ('<left>450</left><top>181</top><width>324</width><height>486</height><aspectratio scalediffuse="false">scale</aspectratio>'
           '<texture background="true" diffuse="fg/m324x486.png">$VAR[FGS_CtxArt]</texture>')
    s = once(s, old, new, 'ctx poster')
    wr('Includes_Fused.xml', s, o)


def guide():
    s = o = rd('MyPVRGuide.xml')
    s = once(s, '<include condition="$EXP[FGS]">FGS_GuideDays</include>',
             '<include condition="Skin.HasSetting(aeon.fglass)">FGS_GuideDays</include><!-- 0.56.56 round3: Fused Glass too -->', 'guide days')
    wr('MyPVRGuide.xml', s, o)


def misc():
    s = o = rd('Includes_Misc.xml')
    # 5 the Fused Glass file manager's arrow between the lists (cards 136-912 / 996-1772, 168-1016)
    i = s.index('<include name="FM_Divider">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    if 'round3: Fused Glass arrow' not in b:
        k = b.rindex('</control>')
        b = (b[:k + len('</control>')] + '<!-- 0.56.56 round3: Fused Glass arrow -->'
             '<control type="image"><left>934</left><top>572</top><width>40</width><height>40</height><aspectratio>keep</aspectratio>'
             '<texture colordiffuse="b3ffffff">icons/af3/arrows-left-right.png</texture><visible>Skin.HasSetting(aeon.fglass)</visible></control>'
             + b[k + len('</control>'):])
        s = s[:i] + b + s[j:]
    # 6 7 the media windows: no header rule, the card fade only in Fused Glass
    for name, top in (('Misc_MediaWindow', 'AG_TopBar'), ('Misc_MediaWindow_L', 'AG_TopBar_L')):
        i = s.index('<include name="%s">' % name)
        j = s.index('\n\t</include>', i)
        b = s[i:j]
        tb = '<include content="%s">' % top
        if tb + '<param name="rule" value="false"/>' not in b:
            b = b.replace(tb, tb + '<param name="rule" value="false"/>', 1)
        b = re.sub(r'(<texture diffuse="aeon/mask_fade_card_sq\.png"[^<]*</texture>\s*<visible>)(?!false)', r'\1false + ', b)
        s = s[:i] + b + s[j:]
    wr('Includes_Misc.xml', s, o)


def common():
    s = o = rd('Includes_Common.xml')
    i = s.index('<include name="AG_TopBar_L">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    if '<param name="rule">' not in b:
        b = b.replace('\t\t<param name="sub"></param>\n', '\t\t<param name="sub"></param>\n\t\t<param name="rule">true</param>\n', 1)
        b = b.replace('<visible>!$EXP[Aeon_Fused] + !$EXP[Aeon_FGlass]</visible></control>',
                      '<visible>[$PARAM[rule]] + !$EXP[Aeon_Fused] + !$EXP[Aeon_FGlass]</visible></control>', 1)
        assert '[$PARAM[rule]]' in b
    wr('Includes_Common.xml', s[:i] + b + s[j:], o)


def views():
    s = o = rd('Includes_Views.xml')
    i = s.index('<!-- 0.56.56 artflush: Aeon / Aeon Glass, flush with the card at 666 -->')
    j = s.index('</control>', i)
    b = s[i:j].replace('<aspectratio align="left" aligny="top">keep</aspectratio>', '<aspectratio align="right" aligny="top">keep</aspectratio>')
    s = s[:i] + b + s[j:]
    # 12 Fused Glass Favourites / Programs: rounded art in fixed boxes (thumb 16:9, add-on icon square)
    k = s.index('<include name="AG_GenericDetail">')
    old = '<visible>$EXP[Aeon_FGlass] + !Window.IsActive(addonbrowser)</visible>'
    new = '<visible>$EXP[Aeon_FGlass] + !Window.IsActive(addonbrowser) + !Window.IsActive(favouritesbrowser) + !Window.IsActive(programs)</visible>'
    if new not in s:
        e = s.index(old, k)
        add = ('</control>'
               '<control type="image"><!-- 0.56.56 round3: Fused Glass Favourites, rounded -->'
               '<left>0</left><top>0</top><width>500</width><height>281</height><aspectratio scalediffuse="false">scale</aspectratio><fadetime>160</fadetime>'
               '<texture background="true" diffuse="fg/m500x281.png" colordiffuse="$VAR[AG_ArtDim]">$VAR[AG_RowIconLarge]</texture>'
               '<visible>$EXP[Aeon_FGlass] + Window.IsActive(favouritesbrowser)</visible></control>'
               '<control type="image"><!-- 0.56.56 round3: Fused Glass Programs, rounded -->'
               '<left>0</left><top>0</top><width>420</width><height>420</height><aspectratio scalediffuse="false">scale</aspectratio><fadetime>160</fadetime>'
               '<texture background="true" diffuse="fg/m420x420.png" colordiffuse="$VAR[AG_ArtDim]">$VAR[AG_RowIconLarge]</texture>'
               '<visible>$EXP[Aeon_FGlass] + Window.IsActive(programs)</visible>')
        s = s[:e] + new + s[e + len(old):]
        c = s.index('</control>', e)               # the end of that image
        s = s[:c] + add + s[c:]
    wr('Includes_Views.xml', s, o)


def addons():
    s = o = rd('AddonBrowser.xml')
    s = once(s, '<visible>$EXP[Aeon_VGlass] + !$EXP[FGS]</visible>', '<visible>$EXP[Aeon_FGlass] + !$EXP[FGS]</visible>', 'addon generic')
    s = once(s, '<visible>![$EXP[Aeon_VGlass]] + Integer.IsGreater(Container.NumItems,0) + !$EXP[FGS]</visible>',
             '<visible>!$EXP[Aeon_FGlass] + Integer.IsGreater(Container.NumItems,0) + !$EXP[FGS]</visible>', 'addon aeon')
    s = once(s, '\t\t<include content="AG_TopBar">\n\t\t\t<param name="index" value="SYS"/>',
             '\t\t<include content="AG_TopBar">\n\t\t\t<param name="rule" value="false"/>\n\t\t\t<param name="index" value="SYS"/>', 'addon rule')
    wr('AddonBrowser.xml', s, o)


def weather():
    s = o = rd('MyWeather.xml')
    marker = '<!-- 0.56.56 round3: Aeon, the forecast card flush with the now card, a second shade -->'
    if marker not in s:
        anchor = '<include content="FGS_LineFrame" condition="$EXP[FGS]"><param name="w" value="880"/><param name="h" value="848"/></include>'
        assert anchor in s
        s = s.replace(anchor, anchor + marker +
                      '<control type="image"><left>-40</left><top>0</top><width>920</width><height>848</height>'
                      '<texture colordiffuse="x_raised">common/white.png</texture><visible>!Skin.HasSetting(aeon.vglass)</visible></control>', 1)
    wr('MyWeather.xml', s, o)


def main():
    textures()
    mask(324, 486, 16)
    dialogs()
    fused()
    guide()
    misc()
    common()
    views()
    addons()
    weather()


if __name__ == '__main__':
    main()
