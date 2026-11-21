# -*- coding: utf-8 -*-
"""0.56.56 Aeon Glass buttons (the user's general note "frosted focus bar, not white"; the box shots of the info pages
showed a white Resume / Browse button with dark ink). Button textures can't read variables, so each look has its
own texture include; the Aeon Glass ones end in _gs (AG_Tex_ButtonPrimary_gs, Aeon_T_*_gs). Their accent focus fill
(AG_Accent, near-white) becomes AG_FocusFill (frosted white in Aeon Glass, see _src/agsweep_05656.py), and the
primary buttons' focused icon / label ink AG_OnAccent becomes AG_FocusInk (white in Aeon Glass, as before elsewhere).
Dialog buttons take Aeon_OnBarInk, which is already white in Aeon Glass (classic focus). Run after agsweep. Repeatable."""
import glob
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
GS = re.compile(r'(<include name="[A-Za-z0-9_]+_gs">)(.*?)(</include>)', re.S)
PRIMARY = ('AG_ButtonPrimary', 'AG_ButtonSecondary', 'VidInfo_Button')   # the includes that draw AG_Tex_ButtonPrimary


def fill(m):
    body = m.group(2).replace('<texturefocus border="28,0,28,0" colordiffuse="$VAR[AG_Accent]">', '<texturefocus border="28,0,28,0" colordiffuse="$VAR[AG_FocusFill]">')
    body = re.sub(r'(<texturefocus[^>]*colordiffuse=")\$VAR\[AG_Accent(_L)?\]"', lambda k: k.group(1) + '$VAR[AG_FocusFill%s]"' % (k.group(2) or ''), body)
    return m.group(1) + body + m.group(3)


def main():
    n = 0
    for f in glob.glob(os.path.join(D, '*.xml')):
        s = io.open(f, encoding='utf-8').read()
        t = GS.sub(fill, s)
        # the primary buttons' focused ink (the include that draws the accent block around its icon and label)
        for name in PRIMARY:
            k = t.find('<include name="%s">' % name)
            if k < 0:
                continue
            e = t.index('\n\t</include>', k)
            seg = t[k:e]
            seg = re.sub(r'(<(?:texture|textcolor)[^>]*?>?)\$VAR\[AG_OnAccent\]', r'\1$VAR[AG_FocusInk]', seg)
            seg = seg.replace('colordiffuse="$VAR[AG_OnAccent]"', 'colordiffuse="$VAR[AG_FocusInk]"')
            seg = seg.replace('<focusedcolor>$VAR[AG_OnAccent]</focusedcolor>', '<focusedcolor>$VAR[AG_FocusInk]</focusedcolor>')
            t = t[:k] + seg + t[e:]
        if t != s:
            io.open(f, 'w', encoding='utf-8', newline='\n').write(t)
            n += 1
            print('agbtn:', os.path.basename(f))
    print('agbtn: files', n)


if __name__ == '__main__':
    main()
