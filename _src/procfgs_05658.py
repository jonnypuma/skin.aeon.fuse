"""0.56.58 procfgs: player process info per look - Fusion style (FGS) square frame, header rule, capitals and
frame-to-frame rules; Aeon: the card sits 60 px higher so it ends above the OSD bar. Repeatable."""
import os
X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
W = os.path.join(X, 'DialogPlayerProcessInfo.xml')
O = os.path.join(X, 'Includes_OSD.xml')
UP = '<animation effect="slide" start="0,0" end="0,-60" time="0" condition="!$EXP[Aeon_VGlass]">Conditional</animation><!-- procfgs: Aeon ends above the OSD bar -->'
s = open(W, encoding='utf-8').read()
old = '''			<include content="AG_Card">
				<param name="color" value="$VAR[AG_Panel]"/>
			</include>'''
new = '''			<include content="Aeon_Glass"><param name="fgs" value="true"/></include>
			<control type="group"><!-- 0.56.58 procfgs: the Fusion style frame -->
				<visible>$EXP[FGS]</visible>
				<control type="image"><left>0</left><top>0</top><width>960</width><height>700</height><texture colordiffuse="c708090c">common/white.png</texture></control>
				<control type="image"><left>0</left><top>0</top><width>960</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>
				<control type="image"><left>0</left><top>699</top><width>960</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>
				<control type="image"><left>0</left><top>0</top><width>1</width><height>700</height><texture colordiffuse="24ffffff">common/white.png</texture></control>
				<control type="image"><left>959</left><top>0</top><width>1</width><height>700</height><texture colordiffuse="24ffffff">common/white.png</texture></control>
				<control type="image"><left>1</left><top>129</top><width>958</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>
				<control type="image"><left>1</left><top>629</top><width>958</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>
			</control>'''
if old in s:
    s = s.replace(old, new, 1)
    # title / lead / hint: capitals in the style
    s = s.replace('''				<label>$LOCALIZE[31215]</label>
			</control>''', '''				<label>$LOCALIZE[31215]</label>
				<visible>!$EXP[FGS]</visible>
			</control>
			<control type="label"><left>40</left><top>32</top><width>880</width><height>30</height><font>st_small_20</font><textcolor>8cffffff</textcolor><label>[UPPERCASE]$LOCALIZE[31215][/UPPERCASE]</label><visible>$EXP[FGS]</visible></control>''', 1)
    s = s.replace('''				<label>$VAR[OSD_Title]</label>
			</control>''', '''				<label>$VAR[OSD_Title]</label>
				<visible>!$EXP[FGS]</visible>
			</control>
			<control type="label"><left>40</left><top>64</top><width>880</width><height>48</height><font>st_ui_28_bold</font><textcolor>ffffffff</textcolor><label>[UPPERCASE]$VAR[OSD_Title][/UPPERCASE]</label><visible>$EXP[FGS]</visible></control>''', 1)
    s = s.replace('''				<top>648</top>''', '''				<top>644</top>''', 1)
assert 'procfgs: the Fusion style frame' in s
if 'procfgs: Aeon ends' not in s:
    s = s.replace('''			<animation effect="fade" start="0" end="100" time="200">WindowOpen</animation>''', UP + '''
			<animation effect="fade" start="0" end="100" time="200">WindowOpen</animation>''', 1)
    s = s.replace('''			<orientation>vertical</orientation>
			<!-- video -->''', '''			<orientation>vertical</orientation>
			''' + UP + '''
			<!-- video -->''', 1)
assert s.count('procfgs: Aeon ends') == 2
open(W, 'w', encoding='utf-8', newline='').write(s)

o = open(O, encoding='utf-8').read()
a = o.index('<include name="OSD_InfoRow">'); b = o.index('</include>', a)
row = o[a:b]
if 'procfgs' not in row:
    r = row.replace('''					<label>$PARAM[key]</label>
				</control>''', '''					<label>$PARAM[key]</label>
					<visible>!$EXP[FGS]</visible>
				</control>
				<control type="label"><left>0</left><top>0</top><width>220</width><height>40</height><font>st_small_20</font><textcolor>8cffffff</textcolor><label>[UPPERCASE]$PARAM[key][/UPPERCASE]</label><visible>$EXP[FGS]</visible></control><!-- procfgs -->''', 1)
    r = r.replace('''					<texture colordiffuse="$VAR[AG_Line]">common/hairline.png</texture>
				</control>''', '''					<texture colordiffuse="$VAR[AG_Line]">common/hairline.png</texture>
					<visible>!$EXP[FGS]</visible>
				</control>
				<control type="image"><left>-39</left><bottom>0</bottom><width>958</width><height>1</height><texture colordiffuse="12ffffff">common/white.png</texture><visible>$EXP[FGS]</visible></control>''', 1)
    assert r.count('$EXP[FGS]') == 4
    o = o[:a] + r + o[b:]
    open(O, 'w', encoding='utf-8', newline='').write(o)
print('ok')
