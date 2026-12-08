# -*- coding: utf-8 -*-
"""0.57.2 Find a setting (the user, 2026-12-08: "do all 1-4 in order"): a search tile at the right end of the
CATEGORIES band in Skin settings. OK runs RunScript(script.aeon.helper,findsetting): the keyboard, the rows whose name
holds the typed words (with their category), OK on one opens its category with the row in focus.
- Aeon (every menu style), Aeon Glass, Fusion: an 83 x 83 cell flush in the band's right end (397-480, 108-191), drawn
  with the category rows' own focus fill and icon colour; Aeon Glass and Fusion get a hairline at 397 so the tile is
  a cell between frame lines. In Tab slab the tile covers the band's checker ornament (deep fill).
- Fused Glass (and the Fuse menu theme): a 52 px circle, 12 px from the category card's right edge, centred on the
  CATEGORIES label.
Navigation: Up from Theme & style and Down from Context menu reach it; Down goes to Theme & style.
Strings 32867-32869 (all languages, strings_0572_find.py). Repeatable. Run from the skin folder."""
import io
import os
import re

X = '1080i'
SS = os.path.join(X, 'SkinSettings.xml')
IS = os.path.join(X, 'Includes_Settings.xml')
MARK = '<!-- 0.57.2 findsetting -->'
FID = 9890
A = '$ADDON[skin.aeon.fuse %d]'
ROUND = '[[$EXP[Aeon_FGlass] + !$EXP[FGS]] | $EXP[Aeon_Fused]]'
SQUARE = '![%s]' % ROUND
FOC = 'Control.HasFocus(%d)' % FID


def img(x, y, w, h, tex, col, vis, extra=''):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture%s colordiffuse="%s">%s</texture><visible>%s</visible></control>' % (x, y, w, h, extra, col, tex, vis))


def tile():
    o = [MARK, '<control type="group">']
    # the square cell
    o.append(img(397, 108, 83, 83, 'common/white.png', 'x_deep', '%s + $EXP[Aeon_MS_tabslab] + !%s' % (SQUARE, FOC)))
    o.append(img(397, 108, 1, 83, 'common/white.png', '$VAR[FGS_FrameCol]', '%s + [$EXP[FGS] | [$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]]]' % SQUARE))
    o.append(img(398, 109, 82, 82, '$VAR[FGS_Aeon_MenuFocusTex]', '$VAR[Aeon_MenuFocusColR]', '%s + %s + [$EXP[FGS] | [$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]]]' % (SQUARE, FOC), ' border="20"'))
    o.append(img(397, 108, 83, 83, '$VAR[FGS_Aeon_MenuFocusTex]', '$VAR[Aeon_MenuFocusColR]', '%s + %s + ![$EXP[FGS] | [$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]]]' % (SQUARE, FOC), ' border="20"'))
    o.append(img(423, 134, 30, 30, 'aeon/icons/search.png', '$VAR[AG_Ink]', '%s + !%s' % (SQUARE, FOC)))
    o.append(img(423, 134, 30, 30, 'aeon/icons/search.png', '$VAR[FGS_Aeon_OnBarIcon]', '%s + %s' % (SQUARE, FOC)))
    # the round one
    o.append(img(404, 117, 52, 52, 'common/aeon_circle_mask.png', '$VAR[Aeon_MenuFocusColR]', '%s + %s' % (ROUND, FOC)))
    o.append(img(415, 128, 30, 30, 'aeon/icons/search.png', '$VAR[AG_Ink]', '%s + !%s' % (ROUND, FOC)))
    o.append(img(415, 128, 30, 30, 'aeon/icons/search.png', '$VAR[FGS_Aeon_OnBarIcon]', '%s + %s' % (ROUND, FOC)))
    o.append('</control>')
    # the button: no textures of its own, the images above draw it
    o.append('<control type="button" id="%d"><left>397</left><top>108</top><width>83</width><height>83</height>'
             '<texturefocus/><texturenofocus/><label/><onclick>RunScript(script.aeon.helper,findsetting)</onclick>'
             '<onup>9559</onup><ondown>9600</ondown><onleft>noop</onleft><onright>noop</onright></control>' % FID)
    return '\n\t\t'.join(o) + '\n\t\t' + MARK.replace('findsetting', 'findsetting end') + '\n'


def main():
    s = io.open(SS, encoding='utf-8').read()
    if MARK in s:
        a = s.index('		' + MARK)
        e = s.index(MARK.replace('findsetting', 'findsetting end')) + len(MARK.replace('findsetting', 'findsetting end')) + 1
        s = s[:a] + s[e:]
    anchor = re.search(r'\t\t<control type="label"><left>144</left><top>112</top>[^\n]*LOCALIZE\[31847\][^\n]*\n', s)
    assert anchor
    s = s[:anchor.end()] + '\t\t' + tile() + s[anchor.end():]
    # Up from Theme & style, Down from Context menu
    s = s.replace('<param name="onright" value="9744"/><param name="onup" value="9559"/>',
                  '<param name="onright" value="9744"/><param name="onup" value="%d"/>' % FID, 1)
    s = re.sub(r'(<param name="key" value="ctxmenu"/>.*?\n\s*<param name="onright" value="9672"/><param name="onup" value="9553"/>'
               r'<param name="ondown" value=")9600("/>)', r'\g<1>%d\2' % FID, s, count=1, flags=re.S)
    assert 'value="%d"/>' % FID in s
    io.open(SS, 'w', encoding='utf-8', newline='').write(s)
    h = io.open(IS, encoding='utf-8').read()
    line = '\t\t<value condition="Control.HasFocus(%d)">%s</value>\n' % (FID, A % 32869)
    if 'Control.HasFocus(%d)">' % FID not in h:
        i = h.index('\n', h.index('<variable name="Dlg_SkinHelp">')) + 1
        h = h[:i] + line + h[i:]
        io.open(IS, 'w', encoding='utf-8', newline='').write(h)
    print('ok')


if __name__ == '__main__':
    main()
