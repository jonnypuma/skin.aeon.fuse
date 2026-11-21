# -*- coding: utf-8 -*-
"""0.56.56 Fusion Pictures, second pass (user's canvas note: "needs to be redone in Fusion style, hard edges, button
style etc. be creative"; the box shot after picfgs still showed a white bar and a rounded photo panel): in Fusion the
focused row is Fusion's dark bar (fg/fgs_bar_dk) flush across the card, white ink; the photo panel is a square sheet
with 1 px frame lines and a shaded caption band under the photo (title, facts, camera) with a rule over it. The photo
and the thumbnails keep their rounded art. Run after _src/picfgs_05656.py. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Aeon_Pics.xml')
MARK = '<!-- 0.56.56 picfgs2 -->'


def rep(b, old, new, n=1):
    if b.count(old) != n:
        raise SystemExit('picfgs2: %d x %r' % (b.count(old), old[:80]))
    return b.replace(old, new)


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index('<include name="Aeon_519_FG">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    b = rep(b, '<control type="image"><left>0</left><top>4</top><width>1000</width><height>56</height><texture colordiffuse="$VAR[AG_Accent_L]">common/white.png</texture><visible>Control.HasFocus(519) + $EXP[FGS]</visible></control>',
            '<control type="image">' + MARK + '<left>0</left><top>0</top><width>1000</width><height>64</height><texture border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texture><visible>Control.HasFocus(519) + $EXP[FGS]</visible></control>')
    a = b.index('<focusedlayout')
    e = b.index('</focusedlayout>', a)
    b = b[:a] + b[a:e].replace('$VAR[AG_OnAccent_L]', '$VAR[FGS_PicInk]') + b[e:]
    for tex in ('<texture border="28" colordiffuse="$VAR[FG_Frost]">fg/r28.png</texture><visible>$EXP[Aeon_FGlass]</visible>',
                '<texture border="28" colordiffuse="$VAR[FG_Edge]">fg/e28.png</texture><visible>$EXP[Aeon_FGlass]</visible>'):
        b = rep(b, tex, tex.replace('$EXP[Aeon_FGlass]</visible>', '$EXP[Aeon_FGlass] + !$EXP[FGS]</visible>'))
    sheet = ('<control type="group"><visible>$EXP[FGS]</visible>'
             '<control type="image"><left>0</left><top>0</top><width>670</width><height>650</height><texture colordiffuse="$VAR[FG_Frost]">common/white.png</texture></control>'
             '<control type="image"><left>1</left><top>505</top><width>668</width><height>144</height><texture colordiffuse="0fffffff">common/white.png</texture></control>'
             '<control type="image"><left>0</left><top>504</top><width>670</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>'
             '<include content="FGS_LineFrame"><param name="w" value="670"/><param name="h" value="650"/></include></control>')
    anchor = '<texture border="28" colordiffuse="$VAR[FG_Edge]">fg/e28.png</texture><visible>$EXP[Aeon_FGlass] + !$EXP[FGS]</visible></control>'
    k = b.index(anchor) + len(anchor)
    b = b[:k] + sheet + b[k:]
    # the caption sits inside the band in Fusion (24 px in)
    for top in ('524', '572', '608'):
        old = '<control type="label"><left>0</left><top>%s</top><width>670</width>' % top
        if b.count(old) != 1:
            raise SystemExit('picfgs2: caption %s' % top)
        b = b.replace(old, '<control type="label"><left>0</left><top>%s</top><width>670</width>'
                           '<animation effect="slide" end="24,0" time="0" condition="$EXP[FGS]">Conditional</animation>' % top)
    s = s[:i] + b + s[j:]
    k = s.index('<include name="Aeon_519_FG">')
    s = (s[:k] + '<variable name="FGS_PicInk">' + MARK + '<value condition="$EXP[FGS]">ffffffff</value><value>$VAR[AG_OnAccent_L]</value></variable>\n\t'
         + s[k:])
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('picfgs2: Includes_Aeon_Pics.xml')


if __name__ == '__main__':
    main()
