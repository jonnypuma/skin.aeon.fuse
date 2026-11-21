# -*- coding: utf-8 -*-
"""0.56.56 edit fields that use the skin default (Defaults.xml <default type="edit">: the Live TV search dialog's text,
and other dialogs' plain edits): the focus bar is always white (aeon_white) but the focused text was Aeon_OnBarInk,
which is white in Aeon Glass (its usual bar is see-through) - white on white (user, 2026-11-21: "white font on white
focus bar in the search box"). Edit_OnInk: dark in Aeon Glass, Aeon_OnBarInk elsewhere. Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
VAR = ('\t<!-- 0.56.56 editink -->\n\t<variable name="Edit_OnInk">\n'
       '\t\t<value condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">ff0f1115</value>\n'
       '\t\t<value>$VAR[Aeon_OnBarInk]</value>\n\t</variable>\n')


def main():
    p = os.path.join(D, 'Defaults.xml')
    s = io.open(p, encoding='utf-8').read()
    i = s.index('<default type="edit">')
    j = s.index('</default>', i)
    b = s[i:j]
    if 'Edit_OnInk' not in b:
        b = b.replace('<focusedcolor>$VAR[Aeon_OnBarInk]</focusedcolor>', '<focusedcolor>$VAR[Edit_OnInk]</focusedcolor>', 1)
        assert 'Edit_OnInk' in b
        s = s[:i] + b + s[j:]
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        print('editink: Defaults.xml')
    q = os.path.join(D, 'Includes_Misc.xml')
    t = io.open(q, encoding='utf-8').read()
    if '<variable name="Edit_OnInk">' not in t:
        k = t.index('\t<include name="Misc_EPGLayouts">')
        t = t[:k] + VAR + t[k:]
        io.open(q, 'w', encoding='utf-8', newline='\n').write(t)
        print('editink: Includes_Misc.xml')


if __name__ == '__main__':
    main()
