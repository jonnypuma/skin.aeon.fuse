# -*- coding: utf-8 -*-
"""0.56.56 Aeon Glass context menu (user's canvas note "why is the panel this color?"; then: "that is legacy from the
base skin. We are using glass panels regardless of time of day"). The classic context menu's panel came from
AG_PanelTex, whose Aeon Glass values were the base skin's time-of-day pictures; AG_IsNight is pinned true, so it was
always dialogs/panel_n_sq.png, an opaque navy sheet (the night colours were retuned to neutral greys long ago, this
picture was not). In Aeon Glass the panel is now the look's own glass card (Aeon_Glass: square shadow, the two frosted
fills that follow Panel opacity / tint, hairline edges), drawn in each of the 24 sizes' place, 40 px in (the picture's
shadow margin). The focused row is the Aeon Glass frosted rectangle (common/aeon_row_glass.png) with white ink, not
Aeon's white bar with dark ink. Aeon, Fused Glass and Fusion unchanged. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
DLG = os.path.join(D, 'Includes_Dialogs.xml')
FU = os.path.join(D, 'Includes_Fused.xml')
MARK = '<!-- 0.56.56 agctx -->'
AG = '$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]'
PAT = re.compile(r'<control type="image"><left>(-?\d+)</left><top>(-?\d+)</top><width>(\d+)</width><height>(\d+)</height>'
                 r'<texture border="72">\$VAR\[AG_PanelTex\]</texture><visible>([^<]*)</visible></control>')


def dialogs(s):
    i = s.index('<include name="Ctx_Classic">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    if MARK in b:
        return s

    def sub(m):
        l, t, w, h, vis = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)
        old = m.group(0).replace('</visible></control>', '</visible><visible>![%s]</visible></control>' % AG)
        card = ('<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
                '<visible>%s</visible><visible>%s</visible><include>Aeon_Glass</include></control>'
                % (l + 40, t + 40, w - 80, h - 80, vis, AG))
        return old + card
    b, n = PAT.subn(sub, b)
    if n != 24:
        raise SystemExit('agctx: %d panels' % n)
    b = b.replace('<include name="Ctx_Classic">', '<include name="Ctx_Classic">' + MARK, 1)
    s = s[:i] + b + s[j:]
    old = '<include name="Ctx_InkGlass"><focusedcolor>aeon_onbar</focusedcolor></include>'
    if old not in s:
        raise SystemExit('agctx: Ctx_InkGlass')
    return s.replace(old, '<include name="Ctx_InkGlass"><focusedcolor>ffffffff</focusedcolor></include>')


def fused(s):
    if MARK in s:
        return s
    old = '<include condition="!Skin.HasSetting(aeon.fglass) + !$EXP[Aeon_Fused]">FG_CtxRowTex_old</include>'
    if s.count(old) != 1:
        raise SystemExit('agctx: FG_CtxRowTex')
    s = s.replace(old, '<include condition="!Skin.HasSetting(aeon.vglass) + !$EXP[Aeon_Fused]">FG_CtxRowTex_old</include>'
                       '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass) + !$EXP[Aeon_Fused]">FG_CtxRowTex_ag</include>')
    k = s.index('<include name="FG_CtxRowTex_old">')
    return (s[:k] + '<include name="FG_CtxRowTex_ag">' + MARK + '<texturefocus colordiffuse="ffffffff">common/aeon_row_glass.png</texturefocus></include>\n\t'
            + s[k:])


def main():
    for p, f in ((DLG, dialogs), (FU, fused)):
        s = io.open(p, encoding='utf-8').read()
        t = f(s)
        if t != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
            print('agctx:', os.path.basename(p))


if __name__ == '__main__':
    main()
