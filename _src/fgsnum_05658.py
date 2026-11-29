"""0.56.58 fgsnum: two Fusion fixes from the everyday-dialog shots (2026-11-27, the user: "ok fix").
1. Number pad: Fusion drew the classic rounded, see-through card over Home. Now FGS_Num on the dialog grid: the entry
   in the left cell, the keys as a frame-line grid right of the divider (3 x 4 digits + Delete / Done), focus bars run
   line to line. Kodi's ids and the classic focus map are kept.
2. Add-on information: the add-on's fanart was drawn as a plain backdrop, so a title-card fanart (the helper's "AEON
   FUSE / HELPER" and its big icon) ran into the facts column and stood behind the rows. In Fusion it now goes through
   a faint trace (10 % instead of the backdrop strength); the add-on still shows its own art.
Repeatable."""
import os

X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
INC = os.path.join(X, 'Includes_Fused.xml')
NUM = os.path.join(X, 'DialogNumeric.xml')
ADD = os.path.join(X, 'DialogAddonInfo.xml')
LINE = '12ffffff'
# the add-on's fanart in Fusion: its own ground, the fanart at 10 % (a title card stays a faint trace), the backdrop dim
FGS_FAN = ('\t\t<control type="group"><visible>$EXP[FGS] + !String.IsEmpty(ListItem.Art(fanart)) + !Skin.HasSetting(aeon.nobackdrop)</visible>'
           '<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height>'
           '<texture colordiffuse="$VAR[AG_Ground]">common/white.png</texture></control>'
           '<control type="image"><left>-40</left><top>-40</top><width>2000</width><height>1160</height><aspectratio>scale</aspectratio>'
           '<fadetime>400</fadetime><texture background="true" colordiffuse="1affffff">$INFO[ListItem.Art(fanart)]</texture></control>'
           '<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height>'
           '<texture colordiffuse="$VAR[FG_BackdropDim]">common/white.png</texture></control></control>')


def img(l, t, w, h, c=LINE):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture colordiffuse="%s">common/white.png</texture></control>' % (l, t, w, h, c))


KEY = ('<font>st_ui_28</font><textcolor>99ffffff</textcolor><focusedcolor>ffffffff</focusedcolor>'
       '<disabledcolor>33ffffff</disabledcolor><align>center</align><aligny>center</aligny><pulseonselect>false</pulseonselect>'
       '<texturefocus border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texturefocus><texturenofocus />'
       '<include>FGS_RowAnim</include>')
RADIO = ('<radiowidth>1</radiowidth><radioheight>1</radioheight><textureradioonfocus /><textureradioonnofocus />'
         '<textureradioofffocus /><textureradiooffnofocus />')
X0, Y0, CW, RH = 811, 181, 180, 96          # keypad cells: 3 x 180 digits, 209 for Delete / Done; rows 96
# id: (col, row, label, up, down, left, right)
KEYS = {11: (0, 0, '$LOCALIZE[12311]', 20, 14, 23, 12), 12: (1, 0, '$LOCALIZE[12312]', 10, 15, 11, 13),
        13: (2, 0, '$LOCALIZE[12313]', 22, 16, 12, 23), 14: (0, 1, '$LOCALIZE[12314]', 11, 17, 23, 15),
        15: (1, 1, '$LOCALIZE[12315]', 12, 18, 14, 16), 16: (2, 1, '$LOCALIZE[12316]', 13, 19, 15, 23),
        17: (0, 2, '$LOCALIZE[12317]', 14, 20, 21, 18), 18: (1, 2, '$LOCALIZE[12318]', 15, 10, 17, 19),
        19: (2, 2, '$LOCALIZE[12319]', 16, 22, 18, 21), 20: (0, 3, '←', 17, 11, 21, 10),
        10: (1, 3, '$LOCALIZE[12310]', 18, 12, 20, 22), 22: (2, 3, '→', 19, 13, 10, 21)}


def key(cid, col, row, label, u, d, l, r):
    kind = 'radiobutton' if cid in (20, 22) else 'button'
    return ('\t\t\t<control type="%s" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<label>%s</label>%s%s<onup>%d</onup><ondown>%d</ondown><onleft>%d</onleft><onright>%d</onright></control>\n'
            % (kind, cid, X0 + col * CW, Y0 + row * RH, CW - 1, RH - 1, label, KEY, RADIO if kind == 'radiobutton' else '',
               u, d, l, r))


def fgs_num():
    fx = X0 + 3 * CW                                # 1351: the Delete / Done column, to the grid's edge (1560)
    out = ['\t<!-- 0.56.58 fgsnum: the number pad on the Fusion dialog grid -->\n\t<include name="FGS_Num">\n'
           '\t\t<control type="group">\n\t\t\t<include>FGS_DlgBack</include>\n\t\t\t<include>Aeon_ClockBox</include>\n'
           '\t\t\t<control type="textbox" id="1"><visible>false</visible></control>\n'
           '\t\t\t<include content="FGS_DlgHeader"><param name="label" value="$INFO[Control.GetLabel(1)]"/></include>\n']
    lines = [img(360, 180, 1200, 1), img(810, 181, 1, 4 * RH - 1, '1affffff'), img(360, 180 + 4 * RH, 1200, 1)]
    for c in (1, 2, 3):
        lines.append(img(810 + c * CW, 181, 1, 4 * RH - 1))
    for r in (1, 3):
        lines.append(img(811, 180 + r * RH, 3 * CW - 1, 1))
    lines.append(img(811, 180 + 2 * RH, 749, 1))
    out += ['\t\t\t%s\n' % x for x in lines]
    out.append('\t\t\t<control type="label" id="4"><left>396</left><top>181</top><width>378</width><height>%d</height>'
               '<align>center</align><aligny>center</aligny><font>st_display_48</font><textcolor>ffffffff</textcolor></control>\n'
               % (4 * RH - 1))
    for cid, v in KEYS.items():
        out.append(key(cid, *v))
    out.append('\t\t\t<control type="button" id="23"><left>%d</left><top>181</top><width>209</width><height>%d</height>'
               '<label>[UPPERCASE]$LOCALIZE[31044][/UPPERCASE]</label>%s<onup>21</onup><ondown>21</ondown><onleft>13</onleft>'
               '<onright>11</onright></control>\n' % (fx, 2 * RH - 1, KEY.replace('st_ui_28', 'uc_st_ui_24_semibold')))
    out.append('\t\t\t<control type="button" id="21"><left>%d</left><top>%d</top><width>209</width><height>%d</height>'
               '<label>[UPPERCASE]$LOCALIZE[20177][/UPPERCASE]</label>%s<onup>23</onup><ondown>23</ondown><onleft>19</onleft>'
               '<onright>17</onright></control>\n' % (fx, 181 + 2 * RH, 2 * RH - 1, KEY.replace('st_ui_28', 'uc_st_ui_24_semibold')))
    out.append('\t\t</control>\n\t</include>\n\t<!-- /0.56.58 fgsnum -->\n')
    return ''.join(out)


def main():
    s = open(INC, encoding='utf-8').read()
    if 'name="FGS_Num"' not in s:
        a = s.index('\t<include name="FGS_Confirm">')
        s = s[:a] + fgs_num() + s[a:]
        open(INC, 'w', encoding='utf-8', newline='').write(s)
    n = open(NUM, encoding='utf-8').read()
    if 'FGS_Num' not in n:
        old = '<include condition="!$EXP[Aeon_MS]">Num_Classic</include>'
        assert n.count(old) == 1
        n = n.replace(old, '<include condition="!$EXP[Aeon_MS] + !$EXP[FGS]">Num_Classic</include>\n'
                           '\t\t<include condition="$EXP[FGS]">FGS_Num</include><!-- 0.56.58 fgsnum -->')
        open(NUM, 'w', encoding='utf-8', newline='').write(n)
    d = open(ADD, encoding='utf-8').read()
    if 'fgsnum' in d and 'fgsfan' not in d:           # the first build (FGS_DlgBack: no dark layer there) comes out
        a = d.index('\n\t\t<!-- 0.56.58 fgsnum: Fusion draws')
        b = d.index('</include>', d.index('<include content="FGS_DlgBack" condition', a)) + len('</include>')
        d = d[:a] + d[b:]
    if 'fgsfan' not in d:
        old = '<param name="cond" value="!String.IsEmpty(ListItem.Art(fanart))"/></include>'
        i = d.index('<include content="Aeon_AddonFanart"')
        assert d.count(old) == 1
        if 'condition="!$EXP[FGS]"' not in d[i:i + 60]:
            d = d.replace('<include content="Aeon_AddonFanart">', '<include content="Aeon_AddonFanart" condition="!$EXP[FGS]">', 1)
        j = d.index(old) + len(old)
        d = d[:j] + ('\n\t\t<!-- 0.56.58 fgsnum (fgsfan): Fusion draws the add-on fanart faint, so a title-card fanart no longer'
                     ' runs into the facts column -->\n') + FGS_FAN + d[j:]
        open(ADD, 'w', encoding='utf-8', newline='').write(d)
    print('ok')


if __name__ == '__main__':
    main()
