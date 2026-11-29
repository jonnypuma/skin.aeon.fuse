"""0.56.58 fgsprofpvr: Profiles and the programme / recording information in the Fusion style (FGS).
- Profiles: the Event log page of the style - frame lines, options column (121..480) | profiles list (481..1820),
  capitals, the grey glass bar frame line to frame line. The other looks' page moves unchanged into Profiles_Classic.
- Programme information (DialogPVRInfo, guide + recording info): the add-on information grid of the style - the
  channel logo and the facts left of the divider, the episode and the plot right of it, the actions as rows under
  them. The other looks' dialog moves unchanged into PVRInfo_Standard.
Repeatable."""
import os
import re

X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
INC = os.path.join(X, 'Includes_Fused.xml')
MISC = os.path.join(X, 'Includes_Misc.xml')
PROF = os.path.join(X, 'SettingsProfile.xml')
PVR = os.path.join(X, 'DialogPVRInfo.xml')

FR = '$VAR[FGS_FrameCol]'


def img(l, t, w, h, c=FR, vis=''):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture colordiffuse="%s">common/white.png</texture>%s</control>' % (l, t, w, h, c, v))


def optrow(kind, cid, extra):
    return ('<control type="%s" id="%d"><width>359</width><height>70</height><font>uc_st_ui_24_semibold</font>'
            '<textcolor>ccffffff</textcolor><focusedcolor>$VAR[FGS_Aeon_OnBarInk]</focusedcolor><disabledcolor>44ffffff</disabledcolor>'
            '<textoffsetx>24</textoffsetx><aligny>center</aligny><include>FGS_RowTex</include>%s</control>' % (kind, cid, extra))


ROWS = '''<control type="image"><left>0</left><top>0</top><width>1339</width><height>1</height><texture colordiffuse="12ffffff">common/white.png</texture></control>
				<control type="image"><left>24</left><top>8</top><width>54</width><height>54</height><texture colordiffuse="0dffffff">common/white.png</texture><visible>String.IsEmpty(ListItem.Icon)</visible></control>
				<control type="image"><left>24</left><top>8</top><width>54</width><height>54</height><aspectratio>scale</aspectratio><texture background="true">$INFO[ListItem.Icon]</texture></control>
				<control type="label"><left>100</left><top>5</top><width>1215</width><height>34</height><aligny>center</aligny><font>st_ui_24_semibold</font><textcolor>ccffffff</textcolor><label>$INFO[ListItem.Label]</label></control>
				<control type="label"><left>100</left><top>37</top><width>1215</width><height>26</height><aligny>center</aligny><font>st_small_20</font><textcolor>66ffffff</textcolor><label>$INFO[ListItem.Label2,$LOCALIZE[31881]  ,]</label></control>'''
FOCUS = '''<control type="image"><left>0</left><top>0</top><width>1339</width><height>1</height><texture colordiffuse="12ffffff">common/white.png</texture><visible>!Control.HasFocus(2)</visible></control>
				<control type="image"><left>-40</left><top>-34</top><width>1419</width><height>150</height><texture border="56" colordiffuse="$VAR[FG_ShadowColM]">fg/sh16.png</texture><visible>Control.HasFocus(2) + $EXP[FGS_ShadowOn]</visible></control>
				<control type="image"><left>0</left><top>0</top><width>1339</width><height>70</height><texture border="20">fg/fgs_bar.png</texture><visible>Control.HasFocus(2)</visible><include>FGS_RowAnim</include></control>
				<control type="image"><left>24</left><top>8</top><width>54</width><height>54</height><texture colordiffuse="0dffffff">common/white.png</texture><visible>String.IsEmpty(ListItem.Icon)</visible></control>
				<control type="image"><left>24</left><top>8</top><width>54</width><height>54</height><aspectratio>scale</aspectratio><texture background="true">$INFO[ListItem.Icon]</texture></control>
				<control type="label"><left>100</left><top>5</top><width>1215</width><height>34</height><aligny>center</aligny><font>st_ui_24_semibold</font><textcolor>ccffffff</textcolor><label>$INFO[ListItem.Label]</label><visible>!Control.HasFocus(2)</visible></control>
				<control type="label"><left>100</left><top>5</top><width>1215</width><height>34</height><aligny>center</aligny><font>st_ui_24_semibold</font><textcolor>$VAR[FGS_Aeon_OnBarInk]</textcolor><label>$INFO[ListItem.Label]</label><visible>Control.HasFocus(2)</visible></control>
				<control type="label"><left>100</left><top>37</top><width>1215</width><height>26</height><aligny>center</aligny><font>st_small_20</font><textcolor>ccffffff</textcolor><label>$INFO[ListItem.Label2,$LOCALIZE[31881]  ,]</label></control>'''


def fgs_profiles():
    lines = '\n\t\t'.join([
        img(120, 108, 1701, 1), img(120, 960, 1701, 1), img(121, 191, 1699, 1),
        img(120, 108, 1, 852), img(480, 108, 1, 852), img(1820, 108, 1, 852)])
    auto = optrow('button', 5, '<height>100</height><aligny>top</aligny><textoffsety>16</textoffsety>'
                  '<label>$LOCALIZE[31271]</label><enable>!Window.IsVisible(ProfileSettings) + !System.HasLoginScreen</enable>')
    auto = auto.replace('<height>70</height><font>', '<font>')  # the 100 px row (first height wins)
    auto = auto.replace('<aligny>center</aligny><include>FGS_RowTex', '<include>FGS_RowTex')
    return '''	<!-- 0.56.58 fgsprofpvr: Profiles in the Fusion style - the Event log page: options | profiles -->
	<include name="FGS_Profiles">
		%(lines)s
		<control type="label"><left>144</left><top>120</top><width>320</width><height>60</height><aligny>center</aligny><font>st_ui_30_semibold</font><textcolor>$VAR[AG_Ink]</textcolor><label>[UPPERCASE]$LOCALIZE[128][/UPPERCASE]</label></control>
		<control type="label"><left>505</left><top>120</top><width>1019</width><height>60</height><aligny>center</aligny><font>st_ui_30_semibold</font><textcolor>$VAR[AG_Ink]</textcolor><label>[UPPERCASE]$LOCALIZE[13200][/UPPERCASE]</label></control>
		<control type="label"><left>1536</left><top>120</top><width>260</width><height>60</height><align>right</align><aligny>center</aligny><font>st_small_20</font><textcolor>80ffffff</textcolor><label>$INFO[Container(2).CurrentItem]  /  $INFO[Container(2).NumItems]</label><visible>Integer.IsGreater(Container(2).NumItems,0)</visible></control>
		<control type="list" id="2">
			<left>481</left><top>191</top><width>1339</width><height>768</height>
			<onup>2</onup><ondown>2</ondown><onleft>9001</onleft><onright>noop</onright>
			<scrolltime tween="cubic" easing="out">200</scrolltime>
			<itemlayout width="1339" height="70">
				%(rows)s
			</itemlayout>
			<focusedlayout width="1339" height="70">
				%(focus)s
			</focusedlayout>
		</control>
		<control type="grouplist" id="9001">
			<left>121</left><top>191</top><width>359</width><height>400</height>
			<orientation>vertical</orientation><itemgap>0</itemgap>
			<onup>9001</onup><ondown>9001</ondown><onleft>noop</onleft><onright>2</onright>
			%(login)s
			%(auto)s
		</control>
		<!-- the auto login choice under its row (the row is 100 high, 191 + 70 .. 361) -->
		<control type="label"><left>145</left><top>311</top><width>311</width><height>34</height><aligny>center</aligny><font>st_small_20</font><textcolor>80ffffff</textcolor><label>$INFO[System.ProfileAutoLogin]</label><visible>!Control.HasFocus(5)</visible></control>
		<control type="label"><left>145</left><top>311</top><width>311</width><height>34</height><aligny>center</aligny><font>st_small_20</font><textcolor>$VAR[FGS_Aeon_OnBarInk]</textcolor><label>$INFO[System.ProfileAutoLogin]</label><visible>Control.HasFocus(5)</visible></control>
	</include>
	<!-- /0.56.58 fgsprofpvr profiles -->
''' % {'lines': lines, 'rows': ROWS, 'focus': FOCUS,
       'login': optrow('radiobutton', 4, '<include>FGS_RadioTex</include><textwidth>240</textwidth><label>$LOCALIZE[31270]</label>'),
       'auto': auto}


def fact(cap, val, vis):
    return ('<control type="group"><width>374</width><height>58</height><visible>%s</visible>'
            '<control type="label"><left>0</left><top>0</top><width>374</width><height>24</height><align>right</align><font>st_cap_14</font>'
            '<textcolor>66ffffff</textcolor><label>[UPPERCASE]%s[/UPPERCASE]</label></control>'
            '<control type="label"><left>0</left><top>22</top><width>374</width><height>30</height><align>right</align><font>st_small_20</font>'
            '<textcolor>ccffffff</textcolor><label>%s</label></control></control>' % (vis, cap, val))


def btn(cid, label, vis):
    return ('<control type="button" id="%d"><include>FGS_DlgRow</include><label>%s</label><visible>%s</visible></control>'
            % (cid, label, vis))


def fgs_pvr():
    G = 'Window.IsActive(PVRGuideInfo)'
    GR = 'Window.IsActive(PVRGuideInfo) | Window.IsActive(PVRRecordingInfo)'
    facts = '\n\t\t\t\t'.join([
        fact('$LOCALIZE[552]', '$INFO[ListItem.StartDate]', '!String.IsEmpty(ListItem.StartDate)'),
        fact('$LOCALIZE[552]', '$INFO[ListItem.Date]', 'String.IsEmpty(ListItem.StartDate) + !String.IsEmpty(ListItem.Date)'),
        fact('$LOCALIZE[555]', '$INFO[ListItem.StartTime]$INFO[ListItem.EndTime, - ,]', '!String.IsEmpty(ListItem.StartTime)'),
        fact('$LOCALIZE[180]', '$INFO[ListItem.Duration]', '!String.IsEmpty(ListItem.Duration)'),
        fact('$LOCALIZE[515]', '$INFO[ListItem.Genre]', '!String.IsEmpty(ListItem.Genre)'),
        fact('$LOCALIZE[20373] · $LOCALIZE[20359]', '$INFO[ListItem.Season]$INFO[ListItem.Episode, · ,]',
             '!String.IsEmpty(ListItem.Episode)'),
    ])
    rows = '\n\t\t\t\t'.join([
        btn(5, '$LOCALIZE[19165]', G), btn(10, '$LOCALIZE[19190]', G), btn(8, '$LOCALIZE[19687]', GR),
        btn(6, '$LOCALIZE[264]', G), btn(9, '$LOCALIZE[19061]', G), btn(11, '$LOCALIZE[826]', G),
        btn(4, '$LOCALIZE[19003]', GR)])
    return '''	<!-- 0.56.58 fgsprofpvr: programme / recording information in the Fusion style - the add-on information grid -->
	<include name="FGS_PVRInfo">
		<control type="group">
			<include>FGS_DlgBack</include>
			<include>Aeon_ClockBox</include>
			<include content="FGS_DlgHeader"><param name="lead" value="$INFO[ListItem.ChannelName]"/><param name="leadvis" value="!String.IsEmpty(ListItem.ChannelName)"/><param name="label" value="$INFO[ListItem.Title]"/></include>
			%(grid)s
			<!-- the logo column: the channel logo, the facts under it -->
			<control type="image"><left>400</left><top>212</top><width>374</width><height>210</height><aspectratio align="right" aligny="top">keep</aspectratio><fadetime>150</fadetime><texture background="true">$INFO[ListItem.Icon]</texture></control>
			<control type="grouplist"><left>400</left><top>450</top><width>374</width><height>500</height><orientation>vertical</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>
				%(facts)s
			</control>
			<!-- right of the divider: the episode, the plot -->
			<control type="label"><left>846</left><top>200</top><width>678</width><height>30</height><font>st_small_20_bold</font><textcolor>fg_mark</textcolor><label>$INFO[ListItem.EpisodeName]</label></control>
			<control type="textbox"><left>846</left><top>236</top><width>678</width><height>210</height><font>st_small_20</font><textcolor>b3ffffff</textcolor><label>$INFO[ListItem.Plot]$INFO[ListItem.Director,[CR][CR]$LOCALIZE[20339]  ,]$INFO[ListItem.Cast,[CR]$LOCALIZE[206]  ,]</label><autoscroll time="3000" delay="6000" repeat="8000">true</autoscroll></control>
			<!-- the actions: rows in the grid (Kodi hides the ones that do not apply) -->
			<control type="grouplist" id="9000">
				<left>810</left><top>461</top><width>750</width><height>490</height>
				<orientation>vertical</orientation><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>
				<onup>9000</onup><ondown>9000</ondown><onleft>noop</onleft><onright>noop</onright>
				%(rows)s
			</control>
			<include content="FGS_DlgHint"><param name="label" value="$ADDON[skin.aeon.fuse 32692]"/></include>
		</control>
	</include>
	<!-- /0.56.58 fgsprofpvr pvr -->
''' % {'grid': '\n\t\t\t'.join([img(360, 180, 1200, 1, '1affffff'), img(810, 181, 1, 770, '1affffff'),
                                 img(811, 460, 749, 1, '12ffffff')]),
       'facts': facts, 'rows': rows}


def move(win, keep_upto, name, cond_new, cond_old_anim=None):
    """move the window's controls after keep_upto (exclusive of it) into include `name` in Includes_Misc"""
    w = open(win, encoding='utf-8').read()
    if name in w:
        return
    i = w.index(keep_upto) + len(keep_upto)
    j = w.rindex('\t</controls>')
    body = w[i:j].strip('\n')
    w = (w[:i] + '\n\t\t<include condition="!$EXP[FGS]">%s</include>\n\t\t<include condition="$EXP[FGS]">%s</include>'
         '<!-- 0.56.58 fgsprofpvr -->\n' % (name, cond_new) + w[j:])
    if cond_old_anim:
        w = w.replace('<include>%s</include>' % cond_old_anim, '<include condition="!$EXP[FGS]">%s</include>' % cond_old_anim, 1)
    open(win, 'w', encoding='utf-8', newline='').write(w)
    m = open(MISC, encoding='utf-8').read()
    body = '\n'.join(l[1:] if l.startswith('\t') else l for l in body.split('\n'))
    m = m.replace('</includes>', '\t<!-- 0.56.58 fgsprofpvr: %s of every look but the Fusion style -->\n'
                  '\t<include name="%s">\n%s\n\t</include>\n</includes>' % (name, name, body), 1)
    open(MISC, 'w', encoding='utf-8', newline='').write(m)


def main():
    s = open(INC, encoding='utf-8').read()
    s = re.sub(r'\t<!-- 0\.56\.58 fgsprofpvr:.*?<!-- /0\.56\.58 fgsprofpvr \w+ -->\n', '', s, flags=re.S)
    anchor = '\t<!-- yes / no: the question in the grid\'s first cell, then the rows -->'
    assert s.count(anchor) == 1
    s = s.replace(anchor, fgs_profiles() + fgs_pvr() + anchor, 1)
    open(INC, 'w', encoding='utf-8', newline='').write(s)
    move(PROF, '''			<param name="title" value="$LOCALIZE[13200]"/>
		</include>''', 'Profiles_Classic', 'FGS_Profiles')
    move(PVR, '\t<controls>', 'PVRInfo_Standard', 'FGS_PVRInfo', 'Anim_DialogOpenClose')
    print('ok')


if __name__ == '__main__':
    main()
