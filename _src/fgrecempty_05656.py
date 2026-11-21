# -*- coding: utf-8 -*-
"""0.56.56 Fused Glass Live TV recordings with none (user's canvas note: "0 recordings"; as Fusion: "if there are no
recordings, don't show an empty frosted panel, there, just have the label say 0 recordings"). In Misc_PVRList (Fused
Glass, not Fusion, which has FGS_Recordings): with no recordings the card is hidden, the list slides out of view (a
list hidden by its own item count would never load) and "0 recordings" stands at the top of the page; the PVR settings
button stays. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')
EXP = ('<expression name="FG_RecEmpty">!$EXP[FGS] + Window.IsActive(TVRecordings) + '
       'Integer.IsEqual(Container(50).NumItems,0) + !Container(50).IsUpdating</expression>')
HEAD = ('\t\t\t<!-- 0.56.56 fgrecempty: no recordings in Fused Glass: the count, no empty card -->\n'
        '\t\t\t<control type="grouplist"><left>120</left><top>232</top><width>1200</width><height>60</height><orientation>horizontal</orientation>'
        '<itemgap>16</itemgap><usecontrolcoords>true</usecontrolcoords><visible>$EXP[FG_RecEmpty]</visible>'
        '<control type="label"><width>auto</width><height>60</height><aligny>center</aligny><font>st_display_40</font><textcolor>fg_mark</textcolor><label>$NUMBER[0]</label></control>'
        '<control type="label"><width>auto</width><height>60</height><aligny>center</aligny><font>st_ui_28_bold</font><textcolor>ffffffff</textcolor><label>[LOWERCASE]$LOCALIZE[19017][/LOWERCASE]</label></control>'
        '</control>\n')


def main():
    s = io.open(P, encoding='utf-8').read()
    o = s
    if 'name="FG_RecEmpty"' not in s:
        k = s.index('\t<include name="Misc_PVRList">')
        s = s[:k] + '\t<!-- 0.56.56 fgrecempty -->\n\t' + EXP + '\n' + s[k:]
    i = s.index('<include name="Misc_PVRList">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    card = ('\t\t\t<control type="group">\n\t\t\t\t<left>102</left>\n\t\t\t\t<top>230</top>\n\t\t\t\t<width>1232</width>\n'
            '\t\t\t\t<height>830</height>\n\t\t\t\t<include>AG_Card</include>\n')
    if card in b and 'fgrecempty' not in b:
        b = b.replace(card, HEAD + card.replace('<height>830</height>\n', '<height>830</height>\n\t\t\t\t<visible>![$EXP[FG_RecEmpty]]</visible>\n'), 1)
        b = b.replace('<control type="list" id="50">',
                      '<control type="list" id="50">\n\t\t\t\t\t<animation effect="slide" end="0,3000" time="0" condition="$EXP[FG_RecEmpty]">Conditional</animation>', 1)
    s = s[:i] + b + s[j:]
    s = s.replace('<label>0</label></control><control type="label"><width>auto</width><height>60</height><aligny>center</aligny><font>st_ui_28_bold</font>',
                  '<label>$NUMBER[0]</label></control><control type="label"><width>auto</width><height>60</height><aligny>center</aligny><font>st_ui_28_bold</font>')
    # the empty-state icon and line ("No recordings") under the heading: not in this case
    i = s.index('<include name="Misc_EmptyStateButton">')
    j = s.index('<control type="group">', i)
    b = s[i:j].replace('<visible>Integer.IsEqual(Container.NumItems,0) + !Container.IsUpdating</visible>',
                       '<visible>Integer.IsEqual(Container.NumItems,0) + !Container.IsUpdating + ![$EXP[FG_RecEmpty]]</visible>')
    s = s[:i] + b + s[j:]
    if s != o:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('fgrecempty: Includes_Misc.xml')


if __name__ == '__main__':
    main()
