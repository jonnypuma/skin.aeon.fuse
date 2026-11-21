# -*- coding: utf-8 -*-
"""0.56.56 Aeon Glass sweep (user's canvas notes: "frosted focus bar, not white. general comment"; Channels / Pictures /
Programs "should use frosted focus bar"; Programs / File manager / Favourites "rounded corners on the dark panel with a
rectangular glass underlay").
1. AG_CardDense and the dialogs' dense card drew a rounded dark sheet (fg/r28) over the square glass card in Aeon Glass;
   the sheet is square now (common/white.png, same tint).
2. Focus bars: Aeon Glass filled its list / button focus with the accent (n_accent, near-white e9e9e9) and dark ink. Every
   SQUARE focus fill (list rows in focused layouts or HasFocus images: Aeon_TexCard20 / 16, Aeon_MenuFocusRowTex,
   common/white.png; buttons' texturefocus on rect_square / white / aeon_flat_card) now takes AG_FocusFill(_L): the
   frosted white (4affffff, as common/aeon_row_glass.png) in Aeon Glass, the accent elsewhere; their ink AG_FocusInk(_L):
   white in Aeon Glass, AG_OnAccent elsewhere. Round OSD buttons, Home menu pills, rings and checks are not focus bars
   and keep the accent. Aeon, Fused Glass, Fusion unchanged. Repeatable."""
import glob
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = '<!-- 0.56.56 agsweep -->'
AG = '$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]'
VARS = (MARK + '\n'
        '\t<variable name="AG_FocusFill"><value condition="%s">4affffff</value><value>$VAR[AG_Accent]</value></variable>\n'
        '\t<variable name="AG_FocusFill_L"><value condition="%s">4affffff</value><value>$VAR[AG_Accent_L]</value></variable>\n'
        '\t<variable name="AG_FocusInk"><value condition="%s">ffffffff</value><value>$VAR[AG_OnAccent]</value></variable>\n'
        '\t<variable name="AG_FocusInk_L"><value condition="%s">ffffffff</value><value>$VAR[AG_OnAccent_L]</value></variable>\n\t') % (AG, AG, AG, AG)
SQ_IMG = ('$VAR[Aeon_TexCard20]', '$VAR[Aeon_TexCard16]', '$VAR[Aeon_MenuFocusRowTex]', 'common/white.png')
SQ_BTN = ('common/rect_square.png', 'common/white.png', 'common/aeon_flat_card.png')
IMG = re.compile(r'<control type="image">(?:(?!</control>).)*?</control>', re.S)
BTN = re.compile(r'<control type="button"(?:(?!</control>).)*?</control>', re.S)
FL = re.compile(r'<focusedlayout.*?</focusedlayout>', re.S)


def swap_col(x):
    return x.replace('$VAR[AG_Accent_L]', '$VAR[AG_FocusFill_L]').replace('$VAR[AG_Accent]', '$VAR[AG_FocusFill]')


def swap_ink(x):
    return x.replace('$VAR[AG_OnAccent_L]', '$VAR[AG_FocusInk_L]').replace('$VAR[AG_OnAccent]', '$VAR[AG_FocusInk]')


def sweep(s):
    n = [0, 0, 0]
    spans = [(m.start(), m.end()) for m in FL.finditer(s)]

    def img(m):
        x = m.group(0)
        if 'colordiffuse="$VAR[AG_Accent' not in x:
            return x
        tex = re.search(r'<texture[^>]*>([^<]*)</texture>', x)
        if not tex or tex.group(1) not in SQ_IMG:
            return x
        w = re.search(r'<width>(\d+)</width>', x)
        if w and int(w.group(1)) < 20:                  # a marker dot, not a bar
            return x
        if not (any(a <= m.start() < b for a, b in spans) or re.search(r'(?<!!)Control\.HasFocus', x)):
            return x
        n[0] += 1
        return swap_col(x)
    s = IMG.sub(img, s)

    def btn(m):
        x = m.group(0)
        f = re.search(r'<texturefocus[^>]*colordiffuse="\$VAR\[AG_Accent(_L)?\]"[^>]*>([^<]*)</texturefocus>', x)
        if not f or f.group(2) not in SQ_BTN:
            return x
        n[1] += 1
        return swap_ink(swap_col(x))
    s = BTN.sub(btn, s)
    # ink: inside focused layouts, and on HasFocus labels outside them
    out, last = [], 0
    for m in FL.finditer(s):
        seg = m.group(0)
        if 'AG_FocusFill' in seg:
            t = swap_ink(seg)
            n[2] += t != seg
            seg = t
        out.append(s[last:m.start()] + seg)
        last = m.end()
    s = ''.join(out) + s[last:]
    # and in every include whose focus fill changed (row includes used inside focused layouts)
    def inc(m):
        x = m.group(0)
        if 'AG_FocusFill' in x and 'AG_OnAccent' in x:
            n[2] += 1
            return swap_ink(x)
        return x
    s = re.sub(r'<include name="[^"]+">.*?\n\t</include>', inc, s, flags=re.S)

    return s, n


def music(s):
    """the song rows take their focused ink from MusicView_FocusInk / Ink2 (variables, not the row include)"""
    for v in ('MusicView_FocusInk', 'MusicView_FocusInk2'):
        k = s.find('<variable name="%s">' % v)
        if k < 0:
            continue
        e = s.index('</variable>', k)
        s = s[:k] + swap_ink(s[k:e]) + s[e:]
    return s


def dense(s):
    old = '<texture border="28" colordiffuse="a60c0c10">fg/r28.png</texture>'
    return s.replace(old, '<texture colordiffuse="a60c0c10">common/white.png</texture>')


def main():
    p = os.path.join(D, 'Includes_Aeon_Glass.xml')
    s = io.open(p, encoding='utf-8').read()
    if MARK in s:
        return
    tot = [0, 0, 0]
    for f in sorted(glob.glob(os.path.join(D, '*.xml'))):
        s = io.open(f, encoding='utf-8').read()
        t, n = sweep(music(dense(s)))
        if t != s:
            io.open(f, 'w', encoding='utf-8', newline='\n').write(t)
            print('agsweep: %s images %d, buttons %d, ink %d' % (os.path.basename(f), n[0], n[1], n[2]))
            tot = [a + b for a, b in zip(tot, n)]
    s = io.open(p, encoding='utf-8').read()
    k = s.index('<includes>') + len('<includes>')
    s = s[:k] + '\n\t' + VARS.rstrip('\t').rstrip('\n') + s[k:]
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('agsweep: total', tot)


if __name__ == '__main__':
    main()
