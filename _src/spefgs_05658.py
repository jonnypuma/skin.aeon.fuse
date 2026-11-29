"""0.56.58 spefgs: the smart playlist editor in the Fusion style (FGS) - the full-screen line grid of FGS_Select -
and the other looks' dialog moved unchanged into SPE_Standard. Repeatable."""
import os
import re

X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
WIN = os.path.join(X, 'SmartPlaylistEditor.xml')
INC = os.path.join(X, 'Includes_Fused.xml')
MISC = os.path.join(X, 'Includes_Misc.xml')

L = 'common/white.png'


def line(l, t, w, h, c='1affffff'):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture colordiffuse="%s">%s</texture></control>' % (l, t, w, h, c, L))


def row(cid, label, kind='button'):
    return ('<control type="%s" id="%d"><width>599</width><include>FGS_DlgRow</include>'
            '<label>%s</label></control>' % (kind, cid, label))


RULEROW = '''<control type="image"><left>0</left><top>69</top><width>599</width><height>1</height><texture colordiffuse="12ffffff">common/white.png</texture></control>
					<control type="label"><left>36</left><top>0</top><width>527</width><height>70</height><aligny>center</aligny><font>uc_st_ui_24_semibold</font><textcolor>66ffffff</textcolor><label>$INFO[ListItem.Label]</label></control>'''
RULEFOC = '''<control type="image"><left>0</left><top>0</top><width>599</width><height>70</height><texture border="20" colordiffuse="ffffffff">fg/fgs_bar_dk.png</texture><visible>Control.HasFocus(10)</visible><include>FGS_RowAnim</include></control>
					<control type="image"><left>0</left><top>69</top><width>599</width><height>1</height><texture colordiffuse="12ffffff">common/white.png</texture><visible>!Control.HasFocus(10)</visible></control>
					<control type="label"><left>36</left><top>0</top><width>527</width><height>70</height><aligny>center</aligny><font>uc_st_ui_24_bold</font><textcolor>ffffffff</textcolor><label>$INFO[ListItem.Label]</label><scroll>true</scroll><visible>Control.HasFocus(10)</visible></control>
					<control type="label"><left>36</left><top>0</top><width>527</width><height>70</height><aligny>center</aligny><font>uc_st_ui_24_semibold</font><textcolor>66ffffff</textcolor><label>$INFO[ListItem.Label]</label><visible>!Control.HasFocus(10)</visible></control>'''

FGS = '''	<!-- 0.56.58 spefgs: the smart playlist editor in the Fusion style: options | rules grid, OK / Cancel row under it -->
	<include name="FGS_SmartPlaylist">
		<control type="group">
			<include>FGS_DlgBack</include>
			<include>Aeon_ClockBox</include>
			<control type="label" id="2"><visible>false</visible></control>
			<include content="FGS_DlgHeader"><param name="label" value="$INFO[Control.GetLabel(2)]"/></include>
			<control type="label"><left>997</left><top>128</top><width>527</width><height>40</height><aligny>center</aligny><font>st_small_20</font><textcolor>80ffffff</textcolor><label>[UPPERCASE]$LOCALIZE[31793][/UPPERCASE]</label></control>
			%(lines)s
			<control type="grouplist" id="500">
				<left>361</left><top>181</top><width>599</width><height>700</height>
				<orientation>vertical</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>
				<onleft>10</onleft><onright>10</onright><onup>9001</onup><ondown>9001</ondown>
				%(rows)s
			</control>
			<control type="list" id="10">
				<left>961</left><top>181</top><width>599</width><height>560</height>
				<onup>10</onup><ondown>9001</ondown><onleft>500</onleft><onright>500</onright>
				<scrolltime tween="cubic" easing="out">200</scrolltime>
				<orientation>vertical</orientation>
				<itemlayout width="599" height="70">
					%(rule)s
				</itemlayout>
				<focusedlayout width="599" height="70">
					%(rulefoc)s
				</focusedlayout>
			</control>
			<control type="textbox"><left>997</left><top>757</top><width>527</width><height>108</height><font>st_small_20</font><textcolor>73ffffff</textcolor><label>$LOCALIZE[31274]</label></control>
			<control type="grouplist" id="9001">
				<left>361</left><top>882</top><width>1199</width><height>69</height>
				<orientation>horizontal</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>
				<onup>500</onup><ondown>500</ondown>
				<control type="button" id="20"><width>300</width><include>FGS_DlgRow</include><label>$LOCALIZE[186]</label></control>
				<control type="button" id="21"><width>300</width><include>FGS_DlgRow</include><label>$LOCALIZE[222]</label></control>
			</control>
			<include content="FGS_DlgHint"><param name="label" value="$ADDON[skin.aeon.fuse 32693]"/></include>
		</control>
	</include>
	<!-- /0.56.58 spefgs -->
'''


def main():
    lines = ''.join([
        line(360, 180, 1200, 1, '24ffffff'),          # grid top
        line(360, 180, 1, 772), line(1560, 180, 1, 772),  # outer verticals down to the button row's foot
        line(960, 180, 1, 701),                       # options | rules
        line(361, 881, 1199, 1), line(360, 951, 1201, 1),
        line(961, 741, 599, 1, '12ffffff'),          # rules list | help text
    ])
    rows = '\n\t\t\t\t'.join([
        row(22, '$LOCALIZE[467]'), row(12, '$LOCALIZE[21433]'),
        '<control type="label" id="1101"><width>599</width><height>70</height><textoffsetx>36</textoffsetx>'
        '<aligny>center</aligny><font>st_small_20</font><textcolor>80ffffff</textcolor>'
        '<label>[UPPERCASE]$LOCALIZE[31272][/UPPERCASE]</label></control>',
        row(16, '$LOCALIZE[21424]'), row(17, '$LOCALIZE[21427]'), row(18, '$LOCALIZE[21429]'),
        row(19, '$LOCALIZE[31273]'), row(23, '$LOCALIZE[21458]'),
        '<control type="radiobutton" id="24"><width>599</width><include>FGS_DlgRow</include>'
        '<label>$LOCALIZE[467]: $LOCALIZE[21459]</label><radiowidth>64</radiowidth><radioheight>32</radioheight>'
        '<radioposx>499</radioposx>'
        '<textureradioonfocus colordiffuse="fg_mark">fg/fgs_toggle_on.png</textureradioonfocus>'
        '<textureradioonnofocus colordiffuse="b3e8b04b">fg/fgs_toggle_on.png</textureradioonnofocus>'
        '<textureradioofffocus colordiffuse="ffffffff">fg/fgs_toggle_off.png</textureradioofffocus>'
        '<textureradiooffnofocus colordiffuse="80ffffff">fg/fgs_toggle_off.png</textureradiooffnofocus></control>',
    ])
    block = FGS % {'lines': lines, 'rows': rows, 'rule': RULEROW, 'rulefoc': RULEFOC}

    s = open(INC, encoding='utf-8').read()
    s = re.sub(r'\t<!-- 0\.56\.58 spefgs:.*?<!-- /0\.56\.58 spefgs -->\n', '', s, flags=re.S)
    anchor = '\t<!-- yes / no: the question in the grid\'s first cell, then the rows -->'
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)
    open(INC, 'w', encoding='utf-8', newline='').write(s)

    w = open(WIN, encoding='utf-8').read()
    if 'SPE_Standard' not in w:
        i = w.index('\t\t<control type="group">')
        j = w.rindex('\t</controls>')
        body = w[i:j]
        w = (w[:i] + '\t\t<include condition="!$EXP[FGS]">SPE_Standard</include>\n'
             '\t\t<include condition="$EXP[FGS]">FGS_SmartPlaylist</include><!-- 0.56.58 spefgs -->\n' + w[j:])
        w = w.replace('<include>Anim_DialogOpenClose</include>',
                      '<include condition="!$EXP[FGS]">Anim_DialogOpenClose</include>', 1)
        open(WIN, 'w', encoding='utf-8', newline='').write(w)
        m = open(MISC, encoding='utf-8').read()
        body = '\n'.join(l[1:] if l.startswith('\t') else l for l in body.rstrip('\n').split('\n'))
        m = m.replace('</includes>', '\t<!-- 0.56.58 spefgs: the smart playlist editor of every look but the Fusion style -->\n'
                      '\t<include name="SPE_Standard">\n' + body + '\n\t</include>\n</includes>', 1)
        open(MISC, 'w', encoding='utf-8', newline='').write(m)
    print('ok')


if __name__ == '__main__':
    main()
