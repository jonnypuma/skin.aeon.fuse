# -*- coding: utf-8 -*-
"""0.56.56 design language (user, 2026-11-20): "Aeon - hard edges, corners meeting, perpendicular etc. Neutral colored
panels, white, rectangular focus bar. Aeon Glass - same as Aeon but with glass panels for menus and library views.
Frosted, rectangular highlight bar" and "Aeon Glass SHALL HAVE HARD EDGES FOR EVERYTHING LIKE AEON". Fused Glass stays
rounded; Fusion (aeon.fgmenu = system) is untouched.

The shared pieces, in Includes_Aeon_Glass.xml (Aeon.vglass is also on in Fused Glass, so "rounded" now keys on
aeon.fglass):
  - the shape textures (knob, switch, pill, 40 px pill, outline, cards; menu twins): rounded only in Fused Glass (and in
    Aeon's own Fuse menu theme, as before); Aeon Glass takes Aeon's square ones
  - Aeon_RoundInfo: the information page's rounded rows no longer in Aeon Glass
  - Aeon_Glass (menu / dialog panel): Aeon Glass draws a square frosted panel with hairline edges and the square shadow,
    as its library copy Aeon_Glass_L already did, instead of the r28 card
  - Aeon Glass's focus options (Frost / Outline / Tight / Pill): square twins of the bars (_src/agsquare_05656.py)
  - AG_PanelTex (Includes_Aeon.xml, the context menu and the classic dialogs): the square mood panels
Run after the generators that write Includes_Aeon_Glass.xml. Repeatable."""
import glob
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
P = os.path.join(D, 'Includes_Aeon_Glass.xml')
SHAPES = ('Aeon_TexKnob', 'Aeon_TexSwitch', 'Aeon_TexPill', 'Aeon_TexPill40', 'Aeon_TexOutline', 'Aeon_TexCard20',
          'Aeon_TexCard16')
MENU = ('Aeon_MenuTexPill', 'Aeon_MenuTexSwitch', 'Aeon_MenuTexKnob', 'Aeon_MenuTexRing', 'Aeon_MenuTexOutline')
AG_VIS = '<visible>$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]</visible>'
SQUARE = '\n'.join([
    '<!-- 0.56.56 aeonhard: Aeon Glass hard-edged like Aeon: square shadow, the two frosted fills, hairline edges -->',
    '\t\t\t<control type="image"><left>-60</left><top>-40</top><right>-60</right><bottom>-80</bottom><texture border="120" colordiffuse="$VAR[AG_Shadow]">aeon/card_shadow.png</texture>' + AG_VIS + '</control>',
    '\t\t\t<control type="image"><left>0</left><top>0</top><right>0</right><bottom>0</bottom><texture colordiffuse="$VAR[AG_FillD]">common/white.png</texture>' + AG_VIS + '</control>',
    '\t\t\t<control type="image"><left>0</left><top>0</top><right>0</right><bottom>0</bottom><texture colordiffuse="$VAR[AG_FillL]">common/white.png</texture>' + AG_VIS + '</control>',
    '\t\t\t<control type="image"><left>0</left><top>0</top><right>0</right><height>1</height><texture colordiffuse="77ffffff">common/white.png</texture>' + AG_VIS + '</control>',
    '\t\t\t<control type="image"><left>0</left><bottom>0</bottom><right>0</right><height>1</height><texture colordiffuse="22ffffff">common/white.png</texture>' + AG_VIS + '</control>',
    '\t\t\t<control type="image"><left>0</left><top>0</top><bottom>0</bottom><width>1</width><texture colordiffuse="30ffffff">common/white.png</texture>' + AG_VIS + '</control>',
    '\t\t\t<control type="image"><right>0</right><top>0</top><bottom>0</bottom><width>1</width><texture colordiffuse="30ffffff">common/white.png</texture>' + AG_VIS + '</control>'])


def var_block(s, name):
    i = s.index('<variable name="%s">' % name)
    return i, s.index('</variable>', i)


def main():
    s = io.open(P, encoding='utf-8').read()
    o = s
    for name in SHAPES:
        i, j = var_block(s, name)
        s = s[:i] + s[i:j].replace('<value condition="Skin.HasSetting(aeon.vglass)">',
                                   '<value condition="Skin.HasSetting(aeon.fglass)">') + s[j:]
    for name in MENU:
        i, j = var_block(s, name)
        s = s[:i] + s[i:j].replace('$EXP[Aeon_Fused] | Skin.HasSetting(aeon.vglass)',
                                   '$EXP[Aeon_Fused] | Skin.HasSetting(aeon.fglass)') + s[j:]
    s = s.replace('<expression name="Aeon_RoundInfo">[$EXP[Aeon_FGlass] | $EXP[Aeon_VGlass] | ',
                  '<expression name="Aeon_RoundInfo">[$EXP[Aeon_FGlass] | ')
    # the menu panel: the four r28 controls (shadow, fills, edge) of Aeon Glass -> the square set
    i = s.index('<include name="Aeon_Glass">')
    j = s.index('</include>', s.index('</definition>', i))
    body = s[i:j]
    if 'aeonhard' not in body:
        m = re.search(r'<!-- 0\.56\.18 aeonglass_info:[^\n]*-->\n(?:\t\t\t<control type="image">[^\n]*fg/(?:r28|e28)\.png[^\n]*\n'
                      r'|\t\t\t<control type="image">[^\n]*FG_Sh_sho28[^\n]*' + re.escape(AG_VIS) + r'</control>\n){4}', body)
        if not m:
            raise SystemExit('aeonhard: Aeon_Glass r28 block not found')
        body = body[:m.start()] + SQUARE + '\n' + body[m.end():]
        s = s[:i] + body + s[j:]
    # focus options: square bars
    for n in ('frost', 'outline', 'tight', 'pill'):
        s = s.replace('">FG_BtnFocusTex_%s</include>' % n, '">AG_BtnFocusTex_%s_sq</include>' % n)
        s = s.replace('<value condition="String.IsEqual(Skin.String(aeon.agfocus),%s)">fg/fx_%s.png</value>' % (n, n),
                      '<value condition="String.IsEqual(Skin.String(aeon.agfocus),%s)">fg/fx_%s_sq.png</value>' % (n, n))
    s = s.replace('\t\t<value>fg/fx_pill.png</value>\n\t</variable>', '\t\t<value>fg/fx_pill_sq.png</value>\n\t</variable>')
    if '<include name="AG_BtnFocusTex_frost_sq">' not in s:
        defs = ''.join('\t<include name="AG_BtnFocusTex_%s_sq"><texturefocus border="20,18,20,24" colordiffuse="ffffffff">'
                       'fg/fxb_%s_sq.png</texturefocus></include>\n' % (n, n) for n in ('frost', 'outline', 'tight', 'pill'))
        k = s.index('\t<include name="AG_BtnFocusTex">')
        s = s[:k] + '\t<!-- 0.56.56 aeonhard: Aeon Glass focus options, square -->\n' + defs + s[k:]
    if s != o:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('aeonhard: Includes_Aeon_Glass.xml')
    # the dialog panels (context menu and the other classic dialogs): Aeon Glass's mood panels, square
    p = os.path.join(D, 'Includes_Aeon.xml')
    s = io.open(p, encoding='utf-8').read()
    i, j = var_block(s, 'AG_PanelTex')
    body = s[i:j]
    for n in ('n', 'e', 'a', 'm'):
        body = body.replace('>dialogs/panel_%s.png</value>' % n, '>dialogs/panel_%s_sq.png</value>' % n)
    if body != s[i:j]:
        s = s[:i] + body + s[j:]
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        print('aeonhard: Includes_Aeon.xml (AG_PanelTex)')
    # the generated texture switches Aeon_T_*: their Glass variant (_g) is rounded; Aeon Glass gets a square twin (_gs),
    # Fused Glass keeps _g where it has no _fg of its own
    s = io.open(P, encoding='utf-8').read()
    o = s
    swap = (('aeon/card20.png', 'common/aeon_flat_card.png'), ('aeon/pill_44.png', 'common/aeon_flat_pill.png'),
            ('common/rect_outline_1_round8.png', 'common/aeon_outline_sq.png'))
    for m in re.finditer(r'\t<include name="(Aeon_T_[0-9a-f]+)_g">([^\n]*)</include>\n', o):
        name, inner = m.group(1), m.group(2)
        if '<include name="%s_gs">' % name not in s:
            sq = inner
            for a, b in swap:
                sq = sq.replace(a, b)
            s = s.replace(m.group(0), m.group(0) + '\t<include name="%s_gs">%s</include>\n' % (name, sq), 1)
        s = s.replace('<include condition="Skin.HasSetting(aeon.vglass)">%s_g</include>' % name,
                      '<include condition="Skin.HasSetting(aeon.fglass)">%s_g</include>\n\t\t'
                      '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">%s_gs</include>' % (name, name))
        s = s.replace('<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">%s_g</include>' % name,
                      '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">%s_gs</include>' % name)
    if s != o:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('aeonhard: Includes_Aeon_Glass.xml (Aeon_T_*_gs)')
    # keyboard keys: Aeon Glass focuses a square key (the rounded r12 one was for Aeon Glass and Fuse)
    p = os.path.join(D, 'Includes_Dialogs.xml')
    s = io.open(p, encoding='utf-8').read()
    t = s.replace('!Skin.HasSetting(aeon.fglass) + [Skin.HasSetting(aeon.vglass) | $EXP[Aeon_Fused]]',
                  '!Skin.HasSetting(aeon.fglass) + [$EXP[Aeon_Fused]]')
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('aeonhard: Includes_Dialogs.xml (keys)')
    # every other "_g" switch of the skin (Glass texture picked on aeon.vglass, rounded): an Aeon Glass square twin _gs
    swap2 = (('aeon/pill_56_line.png', 'common/aeon_outline_sq.png', '8'), ('aeon/pill_40_line.png', 'common/aeon_outline_sq.png', '8'),
             ('aeon/pill_56.png', 'common/aeon_flat_pill.png', None), ('aeon/pill_44.png', 'common/aeon_flat_pill.png', None),
             ('aeon/pill_40.png', 'common/aeon_flat_pill.png', None), ('aeon/card20.png', 'common/aeon_flat_card.png', None),
             ('aeon/card16.png', 'common/aeon_flat_card.png', None),
             ('common/rect_outline_1_round8.png', 'common/aeon_outline_sq.png', '8'))
    for p in sorted(glob.glob(os.path.join(D, '*.xml'))):
        s = io.open(p, encoding='utf-8').read()
        o = s
        for m in re.finditer(r'\t<include name="([A-Za-z0-9_]+)_g">((?:(?!</include>).)*?)</include>\n', o, re.S):
            name, inner = m.group(1), m.group(2)
            if '<include' in inner or '<include name="%s_gs">' % name in s:
                continue
            bare = '<include condition="Skin.HasSetting(aeon.vglass)">%s_g</include>' % name
            ag = '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">%s_g</include>' % name
            if bare not in s and ag not in s:
                continue
            sq = inner
            for a, b, border in swap2:
                if border:
                    sq = re.sub(r'border="[^"]*"( colordiffuse="[^"]*">)%s' % re.escape(a), r'border="%s"\1%s' % (border, b), sq)
                sq = sq.replace(a, b)
            if sq == inner:
                continue
            s = s.replace(m.group(0), m.group(0) + '\t<include name="%s_gs">%s</include>\n' % (name, sq), 1)
            s = s.replace(bare, '<include condition="Skin.HasSetting(aeon.fglass)">%s_g</include>\n\t\t'
                                '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">%s_gs</include>' % (name, name))
            s = s.replace(ag, '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">%s_gs</include>' % name)
        if s != o:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
            print('aeonhard: %s (_gs)' % os.path.basename(p))
    # the focus halo behind a pill button (glow + ring): Fused Glass only (it is pill-shaped; the ring drew in every look)
    p = os.path.join(D, 'Includes_Common.xml')
    s = io.open(p, encoding='utf-8').read()
    i = s.index('<include name="AG_PillHalo">')
    j = s.index('</include>', s.index('</definition>', i))
    body = s[i:j]
    nb = body.replace('<visible>Skin.HasSetting(aeon.vglass)</visible>', '<visible>Skin.HasSetting(aeon.fglass)</visible>')
    nb = nb.replace('aeon/pill_$PARAM[h]_ring.png</texture>\n\t\t\t</control>',
                    'aeon/pill_$PARAM[h]_ring.png</texture>\n\t\t\t\t<visible>Skin.HasSetting(aeon.fglass)</visible>\n\t\t\t</control>')
    if nb != body:
        s = s[:i] + nb + s[j:]
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        print('aeonhard: Includes_Common.xml (AG_PillHalo)')


if __name__ == '__main__':
    main()
