# -*- coding: utf-8 -*-
"""0.56.56 Aeon / Aeon Glass guide (Misc_EPGLayouts_old): text on the guide's solid accent cells is dark (user's canvas
note on the Aeon Glass guide: "Font needs to be dark, when in focus"). Aeon_OnBarInk is white in Aeon Glass because its
usual focus bar is see-through, but the guide fills the focused programme cell and channel bar with the (light) accent.
Misc_EpgOnInk: dark in Aeon Glass, Aeon_OnBarInk otherwise; the focused programme title uses it (the channel column keeps its light ink: in
Aeon Glass its focus is a thin marker, not a filled bar, so dark ink was unreadable). Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')
VARS = ('\t<!-- 0.56.56 epgink -->\n'
        '\t<variable name="Misc_EpgOnInk">\n'
        '\t\t<value condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">ff0f1115</value>\n'
        '\t\t<value>$VAR[Aeon_OnBarInk]</value>\n'
        '\t</variable>\n'
        '\t<variable name="Misc_EpgChInk">\n'
        '\t\t<value>$VAR[AG_Ink2]</value>\n'
        '\t</variable>\n'
        '\t<variable name="Misc_EpgChName">\n'
        '\t\t<value>$VAR[AG_Ink]</value>\n'
        '\t</variable>\n')


def main():
    s = io.open(P, encoding='utf-8').read()
    o = s
    if '<!-- 0.56.56 epgink -->' in s:
        a = s.index('\t<!-- 0.56.56 epgink -->')
        b = s.index('\t<include name="Misc_EPGLayouts">', a)
        s = s[:a] + VARS + s[b:]
    else:
        k = s.index('\t<include name="Misc_EPGLayouts">')
        s = s[:k] + VARS + s[k:]
    i = s.index('<include name="Misc_EPGLayouts_old">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    k = b.index('<focusedchannellayout')
    e = b.index('</focusedchannellayout>', k)
    ch = b[k:e]
    ch = ch.replace('<font>num_20</font>\n\t\t\t\t<textcolor>$VAR[AG_Ink2]</textcolor>', '<font>num_20</font>\n\t\t\t\t<textcolor>$VAR[Misc_EpgChInk]</textcolor>', 1)
    if 'Misc_EpgChName' not in ch:
        ch = ch.replace('<font>un_ui_22_bold</font>\n\t\t\t\t<label>$INFO[ListItem.ChannelName]</label>',
                        '<font>un_ui_22_bold</font>\n\t\t\t\t<textcolor>$VAR[Misc_EpgChName]</textcolor>\n\t\t\t\t<label>$INFO[ListItem.ChannelName]</label>', 1)
    b = b[:k] + ch + b[e:]
    f = b.index('<focusedlayout')
    b = b[:f] + b[f:].replace('<textcolor>$VAR[Aeon_OnBarInk]</textcolor>', '<textcolor>$VAR[Misc_EpgOnInk]</textcolor>')
    s = s[:i] + b + s[j:]
    if s != o:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('epgink: Includes_Misc.xml')


if __name__ == '__main__':
    main()
