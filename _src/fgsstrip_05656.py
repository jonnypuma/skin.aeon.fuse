# -*- coding: utf-8 -*-
"""0.56.56 Fusion library side strips (user's canvas note on the Fusion Strip shot: "sidestrips have to be made in
Fusion style"). Fusion drew Fused Glass's floating capsules and its rounded white focus pill. Now, in Fusion only:
- the left rail (80) and the right letter rail (60) are flush strips, top to bottom, square, with a 1 px frame line on
  their inner edge; the section / music tiles on the rail are square;
- the open options panel (dialogs 1160 / 1166) is a square sheet flush with the screen's left, top and bottom edges
  (0..452), its blur masked to that sheet (fg/bmp_0_0_452_1080_0.png), a 1 px frame line on its right;
- the focused row is Fusion's dark bar (fg/fgs_bar_dk) running frame line to frame line (0..452), white ink;
- the focused letter on the letter rail is the dark bar too, white ink.
Fused Glass, Aeon and Aeon Glass unchanged. Repeatable."""
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', '1080i')
MASK = os.path.join(HERE, '..', 'media', 'fg', 'bmp_0_0_452_1080_0.png')
MARK = '<!-- 0.56.56 fgsstrip -->'
W = 'common/white.png'


def rep(b, old, new, n=None, what=''):
    c = b.count(old)
    if c == 0 or (n is not None and c != n):
        raise SystemExit('fgsstrip %s: %d x %r' % (what, c, old[:90]))
    return b.replace(old, new)


def mask():
    if os.path.exists(MASK):
        return
    im = Image.new('RGBA', (960, 540), (255, 255, 255, 0))     # half size like the other masks (stretched over 1920x1080)
    for y in range(540):
        for x in range(226):
            im.putpixel((x, y), (255, 255, 255, 255))
    im.save(MASK)


def sheet(deep, panel, edge, blur_alpha):
    """the Fusion options sheet, for one of the strip frames"""
    return ('<control type="group">' + MARK + '<visible>$EXP[FGS] + [Window.IsActive(1160) | Window.IsActive(1166)]</visible>'
            '<control type="image"><left>0</left><top>0</top><width>452</width><height>1080</height><texture colordiffuse="%s">%s</texture></control>'
            '<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><aspectratio>stretch</aspectratio><fadetime>300</fadetime>'
            '<texture background="true" diffuse="fg/bmp_0_0_452_1080_0.png" colordiffuse="%s">$INFO[Window(Home).Property(aeon.blur)]</texture><visible>$EXP[FG_PanelBlur]</visible></control>'
            '<control type="image"><left>0</left><top>0</top><width>452</width><height>1080</height><texture colordiffuse="%s">%s</texture></control>'
            '<control type="image"><left>452</left><top>0</top><width>1</width><height>1080</height><texture colordiffuse="%s">%s</texture></control>'
            '</control>' % (deep, W, blur_alpha, panel, W, edge, W))


def frames(s):
    for name in ('Aeon_StripFrame', 'Aeon_StripFrame_L'):
        i = s.index('<include name="%s">' % name)
        j = s.index('\n\t</include>', i)
        b = s[i:j]
        if MARK in b:
            continue
        cond = '<visible>$EXP[Aeon_FGlass] + [Window.IsActive(1160) | Window.IsActive(1166)]'
        b = rep(b, cond, cond + ' + !$EXP[FGS]', what=name)
        b = rep(b, 'colordiffuse="fg_sel">fg/circle.png</texture>', 'colordiffuse="fg_sel">$VAR[FGS_StripDot]</texture>', 2, name)
        edge = ('<control type="image"><left>79</left><top>0</top><width>1</width><height>1080</height><texture colordiffuse="24ffffff">%s</texture>'
                '<visible>$EXP[FGS] + ![Window.IsActive(1160) | Window.IsActive(1166)]</visible></control>' % W)
        k = b.index('</control>', b.index('$VAR[FG_Rail80]')) + len('</control>')
        b = b[:k] + edge + b[k:]
        # the sheet goes in after the Fused Glass panel's edge (so the section icon draws over it)
        a = b.index('colordiffuse="$VAR[FG_EdgeM]">fg/e32.png</texture>')
        k = b.index('</control>', a) + len('</control>')
        b = b[:k] + sheet('lib_x_deep', '$VAR[FG_MenuPanel]', '24ffffff', '$VAR[Aeon_VFanAlphaG]') + b[k:]
        s = s[:i] + b + s[j:]
    return s


def row(s):
    i = s.index('<include name="Aeon_StripRow">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    if MARK in b:
        return s
    pill = ('<control type="image"><left>20</left><top>8</top><width>420</width><height>64</height><texture border="16" colordiffuse="$VAR[Aeon_StripFocusBox]">fg/r16.png</texture>')
    b = rep(b, pill + '<animation', pill.replace('<texture', '<visible>!$EXP[FGS]</visible><texture') + '<animation', 1, 'row')
    bar = ('<control type="image">' + MARK + '<left>0</left><top>0</top><width>452</width><height>80</height>'
           '<texture border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texture><visible>$EXP[FGS]</visible></control>')
    k = b.index('</control>', b.index(pill.replace('<texture', '<visible>!$EXP[FGS]</visible><texture'))) + len('</control>')
    b = b[:k] + bar + b[k:]
    f = b.index('<visible>$PARAM[focused] + Control.HasFocus($PARAM[id])</visible>')
    b = b[:f] + b[f:].replace('$VAR[Aeon_StripFocusTxt]', '$VAR[FGS_StripInk]')
    return s[:i] + b + s[j:]


VARS = ('\t' + MARK + '<variable name="FGS_StripDot"><value condition="$EXP[FGS]">common/white.png</value><value>fg/circle.png</value></variable>'
        '<variable name="FGS_StripInk"><value condition="$EXP[FGS]">ffffffff</value><value>$VAR[Aeon_StripFocusTxt]</value></variable>'
        '<variable name="FGS_StripInk_L"><value condition="$EXP[FGS]">ffffffff</value><value>$VAR[Aeon_StripFocusTxt_L]</value></variable>\n')


def fused(s):
    if MARK in s:
        return s
    for name, fg in (('FG_Rail80', 'fg/rail80.png'), ('FG_Rail60', 'fg/rail60.png'), ('FG_LetterTex', 'fg/letter66x30.png')):
        old = '<variable name="%s"><value condition="Skin.HasSetting(aeon.fglass)">%s</value>' % (name, fg)
        new_tex = 'fg/fgs_bar_dk.png' if name == 'FG_LetterTex' else W
        s = rep(s, old, '<variable name="%s"><value condition="$EXP[FGS]">%s</value><value condition="Skin.HasSetting(aeon.fglass)">%s</value>' % (name, new_tex, fg), 1, name)
    k = s.index('<variable name="FG_Rail80">')
    k = s.rfind('\n', 0, k) + 1
    return s[:k] + VARS + s[k:]


def nav(s):
    i = s.index('<include name="Aeon_V_Nav">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    if MARK in b:
        return s
    anchor = '<texture colordiffuse="$VAR[FG_GlassNavCol]">$VAR[FG_Rail60]</texture><visible>$EXP[Aeon_VGlass]</visible></control>'
    edge = ('<control type="image">' + MARK + '<left>0</left><top>0</top><width>1</width><height>1080</height>'
            '<texture colordiffuse="24ffffff">%s</texture><visible>$EXP[FGS]</visible></control>' % W)
    b = rep(b, anchor, anchor + edge, 1, 'nav')
    return s[:i] + b + s[j:]


def edit(fn, func):
    p = os.path.join(D, fn)
    s = io.open(p, encoding='utf-8').read()
    t = func(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('fgsstrip:', fn)


def main():
    mask()
    edit('Includes_Aeon_Menu.xml', lambda s: row(frames(s)))
    edit('Includes_Fused.xml', fused)
    edit('Includes_Aeon_Views2.xml', nav)
    p = os.path.join(D, 'Includes_Aeon_Video.xml')
    s = io.open(p, encoding='utf-8').read()
    if '$VAR[FGS_StripInk_L]' not in s:
        a = s.index('$VAR[FG_LetterTex]')
        e = s.index('</focusedlayout>', a)
        s = s[:a] + s[a:e].replace('$VAR[Aeon_StripFocusTxt_L]', '$VAR[FGS_StripInk_L]', 1) + s[e:]
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        print('fgsstrip: Includes_Aeon_Video.xml')


if __name__ == '__main__':
    main()
