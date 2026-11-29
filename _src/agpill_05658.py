"""0.56.58 agpill: Aeon Glass docked skip button hard-edged like every Aeon Glass box - the square frosted panel
(Aeon_Glass) instead of Fused Glass's rounded pill, focus = the frosted row texture in the accent with white text.
Both card styles keep their size and height; the right edge sits on the seek line's end (1860). Repeatable."""
import os
X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
FUS = os.path.join(X, 'Includes_Fused.xml')
OSD = os.path.join(X, 'Includes_Aeon_OSD.xml')
AG = '$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]'

BOX = '''	<!-- 0.56.58 agpill: Aeon Glass docked skip button, square: frosted panel, accent frosted focus, white text -->
	<include name="AG_SkipBox">
		<param name="w">424</param>
		<param name="lit">false</param>
		<definition>
			<control type="group">
				<width>$PARAM[w]</width><height>64</height>
				<include>Aeon_Glass</include>
				<control type="image"><left>0</left><top>0</top><right>0</right><bottom>0</bottom><texture colordiffuse="aeon_accent">common/aeon_row_glass.png</texture><visible>$PARAM[lit]</visible></control>
				<control type="image"><left>8</left><top>8</top><width>48</width><height>48</height><texture colordiffuse="1fffffff">fg/circle.png</texture></control>
				<control type="image"><left>8</left><top>8</top><width>48</width><height>48</height><texture colordiffuse="40ffffff">fg/pring/track.png</texture></control>
				<control type="image"><left>8</left><top>8</top><width>48</width><height>48</height><texture colordiffuse="ffffffff">$VAR[Aeon_SkipRingTex]</texture></control>
				<control type="image"><left>22</left><top>22</top><width>20</width><height>20</height><aspectratio>keep</aspectratio><texture colordiffuse="ffffffff">aeon/icons/next.png</texture></control>
				<control type="label"><left>70</left><right>84</right><height>64</height><aligny>center</aligny><font>pl_ui_22_bold</font><textcolor>ffffffff</textcolor><label>$LOCALIZE[31964] $INFO[Window(Home).Property(Skippy.Segment.Type)]</label></control>
				<control type="label"><right>24</right><width>60</width><height>64</height><align>right</align><aligny>center</aligny><font>pl_small_20_semibold</font><textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(Skippy.Segment.Remaining)]</label></control>
			</control>
		</definition>
	</include>
	<!-- /0.56.58 agpill -->
'''

s = open(FUS, encoding='utf-8').read()
if 'name="AG_SkipBox"' not in s:
    anchor = '\t<!-- ================================================================ 0.39.0 Planner -->'
    assert s.count(anchor) == 1
    s = s.replace(anchor, BOX + anchor)
    open(FUS, 'w', encoding='utf-8', newline='').write(s)

o = open(OSD, encoding='utf-8').read()
SL = ('<animation effect="slide" start="0,0" end="-20,0" time="0" condition="%s">Conditional</animation>'
      '<!-- agskip: ends at 1860 -->' % AG)
VT = '<visible>[$EXP[Aeon_FGlass] | Skin.HasSetting(aeon.vglass)] + !$EXP[FG_SkipGlass]</visible>'
VG = '<visible>[$EXP[Aeon_FGlass] | Skin.HasSetting(aeon.vglass)] + $EXP[FG_SkipGlass]</visible>'
if 'agpill' not in o:
    for v in (VT, VG):
        assert o.count(v + SL) == 1, v
        o = o.replace(v + SL, v.replace('[$EXP[Aeon_FGlass] | Skin.HasSetting(aeon.vglass)]', '$EXP[Aeon_FGlass]')
                      + '<!-- agpill: Aeon Glass draws AG_SkipBox -->')
    anchor = '\t\t\t<!-- Aeon theme (0.40.3): box pair above the controls'
    assert o.count(anchor) == 1
    ag = ('\t\t\t<!-- 0.56.58 agpill: Aeon Glass, square; each card style keeps its size, right edge on 1860 -->\n'
          '\t\t\t<control type="group">\n\t\t\t\t<left>1504</left><top>712</top>\n'
          '\t\t\t\t<visible>%s + !$EXP[FG_SkipGlass]</visible>\n'
          '\t\t\t\t<include content="AG_SkipBox"><param name="w" value="356"/><param name="lit" value="Control.HasFocus(88)"/></include>\n'
          '\t\t\t</control>\n'
          '\t\t\t<control type="group">\n\t\t\t\t<left>1436</left><top>664</top>\n'
          '\t\t\t\t<visible>%s + $EXP[FG_SkipGlass]</visible>\n'
          '\t\t\t\t<include content="AG_SkipBox"><param name="w" value="424"/><param name="lit" value="Control.HasFocus(88)"/></include>\n'
          '\t\t\t</control>\n') % (AG, AG)
    o = o.replace(anchor, ag + anchor)
    open(OSD, 'w', encoding='utf-8', newline='').write(o)
print('ok')
