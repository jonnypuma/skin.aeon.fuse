# -*- coding: utf-8 -*-
"""0.56.59 fgscp: the Fusion colour picker's contrast samples (the colour on white and on the dark ground) were the
rounded Fused Glass pills (fg/r16 + fg/e16). The user's canvas note (board 12, 2026-11-28): "white pill is Fused Glass
style not Fusion style". Now two square cells running frame line to frame line under the preview (1181..1819), a
divider between them, rules above and below, as Fusion draws its rows. fgscolour_05653.py writes the same since this
version; this patches Includes_FGSWin.xml in place. Repeatable."""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fgswin_05653 as fw  # noqa: E402

F = os.path.join(HERE, '..', '1080i', 'Includes_FGSWin.xml')
HEX = '$INFO[Container(6).ListItem.Label2]'


def old():
    return (fw.img(1200, 640, 290, 70, 'fg/r16.png', 'ffffffff').replace('<texture colordiffuse', '<texture border="16" colordiffuse') +
            '<control type="label"><left>1200</left><top>640</top><width>290</width><height>70</height><align>center</align><aligny>center</aligny><font>st_ui_26_semibold</font>'
            '<textcolor>%s</textcolor><label>Aa  $INFO[Window(Home).Property(aeon.cp.white)]</label></control>' % HEX +
            fw.img(1510, 640, 290, 70, 'fg/r16.png', 'ff08090c').replace('<texture colordiffuse', '<texture border="16" colordiffuse') +
            fw.img(1510, 640, 290, 70, 'fg/e16.png', '33ffffff').replace('<texture colordiffuse', '<texture border="16" colordiffuse') +
            '<control type="label"><left>1510</left><top>640</top><width>290</width><height>70</height><align>center</align><aligny>center</aligny><font>st_ui_26_semibold</font>'
            '<textcolor>%s</textcolor><label>Aa  $INFO[Window(Home).Property(aeon.cp.dark)]</label></control>' % HEX +
            fw.img(1764, 650, 22, 22, 'aeon/icons/check.png', 'fg_mark', '!String.IsEmpty(Window(Home).Property(aeon.cp.ok))'))


def new():
    return ('<!-- 0.56.59 fgscp: square cells, frame line to frame line -->' +
            fw.line(1181, 639, 639) + fw.line(1181, 710, 639) +
            fw.img(1181, 640, 319, 70, 'common/white.png', 'ffffffff') +
            '<control type="label"><left>1181</left><top>640</top><width>319</width><height>70</height><align>center</align><aligny>center</aligny><font>st_ui_26_semibold</font>'
            '<textcolor>%s</textcolor><label>Aa  $INFO[Window(Home).Property(aeon.cp.white)]</label></control>' % HEX +
            fw.line(1500, 640, 1, 70) +
            fw.img(1501, 640, 319, 70, 'common/white.png', 'ff08090c') +
            '<control type="label"><left>1501</left><top>640</top><width>319</width><height>70</height><align>center</align><aligny>center</aligny><font>st_ui_26_semibold</font>'
            '<textcolor>%s</textcolor><label>Aa  $INFO[Window(Home).Property(aeon.cp.dark)]</label></control>' % HEX +
            fw.img(1778, 664, 22, 22, 'aeon/icons/check.png', 'fg_mark', '!String.IsEmpty(Window(Home).Property(aeon.cp.ok))'))


if __name__ == '__main__':
    s = io.open(F, encoding='utf-8').read()
    if '0.56.59 fgscp' not in s:
        assert s.count(old()) == 1
        s = s.replace(old(), new())
        io.open(F, 'w', encoding='utf-8', newline='').write(s)
    print('ok')
