# -*- coding: utf-8 -*-
"""0.56.57 Aeon Glass keyboard and dialog buttons (user's canvas note on the Aeon Glass keyboard: "Font is black on
frosted background. font should still be white"). AG_DialogButton (OK / Cancel and every classic dialog button),
AG_KeyboardKey (the letters) and AG_KeyboardFunc (Symbols, Caps, Shift, arrows, Space, Delete) take their focused ink
from Aeon_AccentText (aeon_onaccent, dark: made for a white fill). Their fill is frosted in Aeon Glass now
(agbtn_05656 for the buttons; here the keys' Dlg_Tex_Key_Plain: AG_Accent -> AG_FocusFill), so the ink goes white in
Aeon Glass through AG_FocusInkBtn (Aeon_AccentText elsewhere: Aeon unchanged). Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Dialogs.xml')
MARK = '<!-- 0.56.57 agkbink -->'
VAR = ('<variable name="AG_FocusInkBtn">' + MARK + '<value condition="$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]">ffffffff</value>'
       '<value>$VAR[Aeon_AccentText]</value></variable>\n\t')


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    for name in ('AG_DialogButton', 'AG_KeyboardKey', 'AG_KeyboardFunc'):
        i = s.index('<include name="%s">' % name)
        j = s.index('</include>', s.index('<focusedcolor>', i))
        seg = s[i:j]
        if seg.count('<focusedcolor>$VAR[Aeon_AccentText]</focusedcolor>') != 1:
            raise SystemExit('agkbink: %s' % name)
        s = s[:i] + seg.replace('<focusedcolor>$VAR[Aeon_AccentText]</focusedcolor>', '<focusedcolor>$VAR[AG_FocusInkBtn]</focusedcolor>') + s[j:]
    i = s.index('<include name="Dlg_Tex_Key_Plain">')
    j = s.index('</include>', i)
    seg = s[i:j]
    old = '<texturefocus colordiffuse="$VAR[AG_Accent]">common/white.png</texturefocus>'
    if seg.count(old) != 1:
        raise SystemExit('agkbink: Dlg_Tex_Key_Plain')
    s = s[:i] + seg.replace(old, '<texturefocus colordiffuse="$VAR[AG_FocusFill]">common/white.png</texturefocus>') + s[j:]
    k = s.index('<include name="AG_DialogButton">')
    s = s[:k] + VAR + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('agkbink: Includes_Dialogs.xml')


if __name__ == '__main__':
    main()
