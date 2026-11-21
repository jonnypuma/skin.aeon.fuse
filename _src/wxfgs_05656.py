# -*- coding: utf-8 -*-
"""0.56.56 Fusion Weather (user's canvas note on Fusion Weather: "needs to be redone in Fused Glass style, hard edges,
button style etc." - the Fused Glass style is Fusion now): Fusion drew Weather exactly as Fused Glass (rounded cards,
pill buttons). In Fusion the two cards give way to Fusion's 1 px frame lines (as its file manager and Live TV pages)
and the three buttons are square outlined cells in capitals with Fusion's focus bar (fg/fgs_bar_dk.png). The forecast
rows keep the look's menu focus. Fused Glass, Aeon and Aeon Glass unchanged. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
LINE = '<control type="image"><left>%s</left><top>%s</top><width>%s</width><height>%s</height><texture colordiffuse="24ffffff">common/white.png</texture></control>'
DEFS = ('\t<!-- 0.56.56 wxfgs: Fusion frame lines and square buttons -->\n'
        '\t<include name="FGS_LineFrame">\n\t\t<param name="w">100</param>\n\t\t<param name="h">100</param>\n\t\t<definition>\n\t\t\t'
        + LINE % (0, 0, '$PARAM[w]', 1) + LINE % (0, '$PARAM[h]', '$PARAM[w]', 1)
        + LINE % (0, 0, 1, '$PARAM[h]') + LINE % ('$PARAM[w]', 0, 1, '$PARAM[h]') +
        '\n\t\t</definition>\n\t</include>\n'
        '\t<include name="FGS_SquareButton">\n\t\t<param name="width">240</param>\n\t\t<param name="visible">true</param>\n\t\t<definition>\n'
        '\t\t\t<control type="button" id="$PARAM[id]"><width>$PARAM[width]</width><height>dialog_row_h</height><label>[UPPERCASE]$PARAM[label][/UPPERCASE]</label>'
        '<font>st_cap_16</font><textcolor>ccffffff</textcolor><focusedcolor>ffffffff</focusedcolor><disabledcolor>44ffffff</disabledcolor>'
        '<align>center</align><aligny>center</aligny><texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus>'
        '<texturenofocus border="10" colordiffuse="33ffffff">common/rect_outline_1.png</texturenofocus>'
        '<onclick>$PARAM[onclick]</onclick><visible>$PARAM[visible]</visible></control>\n'
        '\t\t</definition>\n\t</include>\n')

BTN = re.compile(r'(\t\t\t)<include content="AG_DialogButton">\n((?:\t\t\t\t<param [^\n]*\n)+)\t\t\t</include>\n')


def weather(s):
    if 'wxfgs' in s:
        return s
    cards = [('760', '620'), ('880', '848')]
    n = [0]

    def card(m):
        w, h = cards[n[0]]
        n[0] += 1
        return ('<include condition="!$EXP[FGS]">AG_Card</include><!-- 0.56.56 wxfgs -->'
                '<include content="FGS_LineFrame" condition="$EXP[FGS]"><param name="w" value="%s"/><param name="h" value="%s"/></include>' % (w, h))
    s = re.sub(r'<include>AG_Card</include>', card, s, count=2)
    if n[0] != 2:
        raise SystemExit('wxfgs: cards')

    def btn(m):
        ind, params = m.group(1), m.group(2)
        fgs = params.replace('name="width" value="200"', 'name="width" value="240"')
        return (ind + '<include content="AG_DialogButton" condition="!$EXP[FGS]">\n' + params + ind + '</include>\n'
                + ind + '<include content="FGS_SquareButton" condition="$EXP[FGS]">\n' + fgs + ind + '</include>\n')
    s, k = BTN.subn(btn, s)
    if k != 3:
        raise SystemExit('wxfgs: buttons %d' % k)
    return s


def fgswin(s):
    if 'wxfgs' in s:
        return s
    k = s.rindex('</includes>')
    return s[:k] + DEFS + s[k:]


def rw(name, fn):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('wxfgs:', name)


def main():
    rw('Includes_FGSWin.xml', fgswin)
    rw('MyWeather.xml', weather)


if __name__ == '__main__':
    main()
