# -*- coding: utf-8 -*-
"""0.56.56 Aeon / Aeon Glass Live TV Channels and Recordings in the guide's shape (user's canvas notes on Aeon Channels:
"needs overhaul to match Aeon style, hard edges etc. should look more like the guide below", "gap between edge and
highlight bar", "move channel name here"; Aeon / Aeon Glass Recordings: "needs overhaul").
Misc_PVRGuideList replaces the card + list + side panel (Misc_PVRList) outside Fused Glass:
  - full width (120-1800) like the guide's grid, a column header row (cap_20, hairline under it) at 250
  - 66 px rows with hairlines, the guide's focus fill (FG_EpgCellFocus) edge to edge and its ink (Misc_EpgOnInk)
  - Channels: number, logo, the channel name beside the logo, the programme on now with its progress, the next one
  - Recordings: title, channel, date
  - the selected programme under the list (rule at 910, title / time / genre, plot), as in the guide
Fused Glass keeps Misc_PVRList / FG_PVRChannels; Fusion keeps FGS_Recordings. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MISC = os.path.join(D, 'Includes_Misc.xml')

INC = '''	<!-- 0.56.56 aeonpvrlist: Aeon / Aeon Glass Channels and Recordings in the guide's shape -->
	<variable name="Misc_PVRGInk"><value condition="Control.HasFocus(50)">$VAR[Misc_EpgOnInk]</value><value>$VAR[AG_Ink]</value></variable>
	<variable name="Misc_PVRGInk2"><value condition="Control.HasFocus(50)">$VAR[Misc_EpgOnInk]</value><value>$VAR[AG_Ink2]</value></variable>
	<include name="Misc_PVRGuideRow_channels">
		<param name="focused">false</param>
		<definition>
			<control type="label"><left>12</left><top>0</top><width>60</width><height>66</height><aligny>center</aligny><font>num_20</font><textcolor>$VAR[AG_Ink3]</textcolor><label>$INFO[ListItem.ChannelNumberLabel]</label><visible>![$PARAM[focused] + Control.HasFocus(50)]</visible></control>
			<control type="label"><left>12</left><top>0</top><width>60</width><height>66</height><aligny>center</aligny><font>num_20</font><textcolor>$VAR[Misc_EpgOnInk]</textcolor><label>$INFO[ListItem.ChannelNumberLabel]</label><visible>$PARAM[focused] + Control.HasFocus(50)</visible></control>
			<control type="image"><left>68</left><top>9</top><width>56</width><height>48</height><aspectratio>keep</aspectratio><texture background="true">$INFO[ListItem.Icon]</texture></control>
			<control type="label"><left>140</left><top>0</top><width>440</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[AG_Ink]</textcolor><label>$INFO[ListItem.ChannelName]</label><visible>![$PARAM[focused] + Control.HasFocus(50)]</visible></control>
			<control type="label"><left>140</left><top>0</top><width>440</width><height>66</height><aligny>center</aligny><font>un_ui_22_bold</font><textcolor>$VAR[Misc_EpgOnInk]</textcolor><scroll>true</scroll><label>$INFO[ListItem.ChannelName]</label><visible>$PARAM[focused] + Control.HasFocus(50)</visible></control>
			<control type="label"><left>600</left><top>0</top><width>560</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[AG_Ink2]</textcolor><label>$INFO[ListItem.Title]</label><visible>![$PARAM[focused] + Control.HasFocus(50)]</visible></control>
			<control type="label"><left>600</left><top>0</top><width>560</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[Misc_EpgOnInk]</textcolor><label>$INFO[ListItem.Title]</label><visible>$PARAM[focused] + Control.HasFocus(50)</visible></control>
			<control type="progress"><left>600</left><top>54</top><width>560</width><height>2</height><info>ListItem.Progress</info><visible>ListItem.HasEpg + !ListItem.IsRecording</visible></control>
			<control type="label"><left>1190</left><top>0</top><width>478</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[AG_Ink3]</textcolor><label>$INFO[ListItem.NextStartTime,,   ]$INFO[ListItem.NextTitle]</label><visible>![$PARAM[focused] + Control.HasFocus(50)]</visible></control>
			<control type="label"><left>1190</left><top>0</top><width>478</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[Misc_EpgOnInk]</textcolor><label>$INFO[ListItem.NextStartTime,,   ]$INFO[ListItem.NextTitle]</label><visible>$PARAM[focused] + Control.HasFocus(50)</visible></control>
		</definition>
	</include>
	<include name="Misc_PVRGuideRow_recordings">
		<param name="focused">false</param>
		<definition>
			<control type="label"><left>12</left><top>0</top><width>850</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[AG_Ink]</textcolor><label>$INFO[ListItem.Label]</label><visible>![$PARAM[focused] + Control.HasFocus(50)]</visible></control>
			<control type="label"><left>12</left><top>0</top><width>850</width><height>66</height><aligny>center</aligny><font>un_ui_22_bold</font><textcolor>$VAR[Misc_EpgOnInk]</textcolor><scroll>true</scroll><label>$INFO[ListItem.Label]</label><visible>$PARAM[focused] + Control.HasFocus(50)</visible></control>
			<control type="label"><left>880</left><top>0</top><width>420</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[AG_Ink2]</textcolor><label>$INFO[ListItem.ChannelName]</label><visible>![$PARAM[focused] + Control.HasFocus(50)]</visible></control>
			<control type="label"><left>880</left><top>0</top><width>420</width><height>66</height><aligny>center</aligny><font>un_ui_22</font><textcolor>$VAR[Misc_EpgOnInk]</textcolor><label>$INFO[ListItem.ChannelName]</label><visible>$PARAM[focused] + Control.HasFocus(50)</visible></control>
			<control type="label"><left>1320</left><top>0</top><width>348</width><height>66</height><align>right</align><aligny>center</aligny><font>small_20</font><textcolor>$VAR[AG_Ink3]</textcolor><label>$INFO[ListItem.Label2]</label><visible>![$PARAM[focused] + Control.HasFocus(50)]</visible></control>
			<control type="label"><left>1320</left><top>0</top><width>348</width><height>66</height><align>right</align><aligny>center</aligny><font>small_20</font><textcolor>$VAR[Misc_EpgOnInk]</textcolor><label>$INFO[ListItem.Label2]</label><visible>$PARAM[focused] + Control.HasFocus(50)</visible></control>
		</definition>
	</include>
	<include name="Misc_PVRGuideList">
		<param name="kind">channels</param>
		<param name="h1"></param>
		<param name="h2"></param>
		<param name="h3"></param>
		<param name="x2">600</param>
		<param name="x3" value="1190"/>
		<param name="align3">left</param>
		<param name="plot_w">1680</param>
		<param name="empty_label">$ADDON[skin.aeon.fuse 32297]</param>
		<definition>
			@@RECEMPTY@@
			<!-- column heads, as the guide's time ruler -->
			<control type="group">
				<left>page_margin</left>
				<top>misc_pvr_top</top>
				<visible>Integer.IsGreater(Container.NumItems,0)</visible>
				<control type="label"><left>12</left><top>0</top><width>560</width><height>45</height><aligny>center</aligny><font>cap_20</font><textcolor>$VAR[AG_Ink3]</textcolor><label>$PARAM[h1]</label></control>
				<control type="label"><left>$PARAM[x2]</left><top>0</top><width>560</width><height>45</height><aligny>center</aligny><font>cap_20</font><textcolor>$VAR[AG_Ink3]</textcolor><label>$PARAM[h2]</label></control>
				<control type="label"><left>$PARAM[x3]</left><top>0</top><width>478</width><height>45</height><align>$PARAM[align3]</align><aligny>center</aligny><font>cap_20</font><textcolor>$VAR[AG_Ink3]</textcolor><label>$PARAM[h3]</label></control>
				<control type="image"><left>0</left><top>44</top><width>1680</width><height>rule_h</height><texture colordiffuse="$VAR[AG_Line2]">common/hairline.png</texture></control>
			</control>
			<control type="group" id="9100">
				<defaultcontrol always="true">50</defaultcontrol>
				<control type="list" id="50">
					<animation effect="slide" end="0,3000" time="0" condition="$EXP[FG_RecEmpty]">Conditional</animation>
					<left>page_margin</left>
					<top>295</top>
					<width>1680</width>
					<height>594</height>
					<onup>9001</onup>
					<ondown>noop</ondown>
					<onleft>noop</onleft>
					<onright>60</onright>
					<pagecontrol>60</pagecontrol>
					<scrolltime tween="cubic" easing="out">200</scrolltime>
					<viewtype label="535">list</viewtype>
					<itemlayout height="66" width="1680"><include content="Misc_PVRGuideRow_$PARAM[kind]"/><control type="image"><left>0</left><bottom>0</bottom><width>1680</width><height>rule_h</height><texture colordiffuse="$VAR[AG_Line]">common/hairline.png</texture></control></itemlayout>
					<focusedlayout height="66" width="1680"><control type="image"><left>0</left><top>0</top><width>1680</width><height>66</height><include>FG_EpgCellFocus</include><visible>Control.HasFocus(50)</visible></control><include content="Misc_PVRGuideRow_$PARAM[kind]"><param name="focused" value="true"/></include><control type="image"><left>0</left><bottom>0</bottom><width>1680</width><height>rule_h</height><texture colordiffuse="$VAR[AG_Line]">common/hairline.png</texture></control></focusedlayout>
				</control>
				<include content="Misc_EmptyStateButton">
					<param name="top" value="misc_pvr_top"/>
					<param name="label" value="$PARAM[empty_label]"/>
				</include>
			</control>
			<include content="AG_Scrollbar">
				<param name="id" value="60"/>
				<param name="left" value="1828"/>
				<param name="top" value="295"/>
				<param name="height" value="594"/>
				<param name="onleft" value="50"/>
				<param name="onright" value="50"/>
				<param name="onback" value="50"/>
				<param name="showonepage" value="false"/>
			</include>
			<!-- the selected programme, as under the guide -->
			<control type="group">
				<left>page_margin</left>
				<top>910</top>
				<width>page_width</width>
				<visible>Integer.IsGreater(Container.NumItems,0)</visible>
				<include content="AG_Rule"><param name="left" value="0"/><param name="top" value="0"/></include>
				<control type="grouplist">
					<left>0</left><top>16</top><width>$PARAM[plot_w]</width><height>40</height><orientation>horizontal</orientation><itemgap>24</itemgap><usecontrolcoords>true</usecontrolcoords>
					<control type="label"><width max="1000">auto</width><height>40</height><font>un_ui_22_bold</font><label>$VAR[Misc_PVRTitle]$INFO[ListItem.EpisodeName,  ·  ,]</label></control>
					<control type="label"><top>4</top><width max="700">auto</width><height>34</height><font>cap_20</font><textcolor>$VAR[AG_Accent]</textcolor><label>$INFO[ListItem.StartTime]$INFO[ListItem.EndTime, - ,]$INFO[ListItem.Genre,  ·  ,]</label></control>
				</control>
				<control type="textbox"><left>0</left><top>62</top><width>$PARAM[plot_w]</width><height>66</height><font>body_24</font><label>$INFO[ListItem.Plot]</label><autoscroll delay="6000" time="3000" repeat="10000">true</autoscroll></control>
			</control>
		</definition>
	</include>
'''

CHANNELS_OLD = re.compile(r'\t\t<include content="Misc_PVRList" condition="!Skin.HasSetting\(aeon.fglass\)">.*?\n\t\t</include>\n', re.S)
CHANNELS_NEW = '''		<include content="Misc_PVRGuideList" condition="!Skin.HasSetting(aeon.fglass)"><!-- 0.56.56 aeonpvrlist -->
			<param name="kind" value="channels"/>
			<param name="h1" value="$LOCALIZE[19029]"/>
			<param name="h2" value="$LOCALIZE[19030]"/>
			<param name="h3" value="$LOCALIZE[19031]"/>
			<param name="x2" value="600"/>
			<param name="x3" value="1190"/>
			<param name="align3" value="left"/>
			<param name="plot_w" value="1680"/>
			<param name="empty_label" value="$ADDON[skin.aeon.fuse 32356]"/>
		</include>
'''
REC_OLD = '''		<include content="Misc_PVRList" condition="!$EXP[FGS]">
			<param name="label2" value="$INFO[ListItem.Label2]"/>
			<param name="empty_label" value="$ADDON[skin.aeon.fuse 32357]"/>
		</include>
'''
REC_NEW = '''		<include content="Misc_PVRList" condition="!$EXP[FGS] + Skin.HasSetting(aeon.fglass)">
			<param name="label2" value="$INFO[ListItem.Label2]"/>
			<param name="empty_label" value="$ADDON[skin.aeon.fuse 32357]"/>
		</include>
		<include content="Misc_PVRGuideList" condition="!Skin.HasSetting(aeon.fglass)"><!-- 0.56.56 aeonpvrlist -->
			<param name="kind" value="recordings"/>
			<param name="h1" value="$LOCALIZE[369]"/>
			<param name="h2" value="$LOCALIZE[19029]"/>
			<param name="h3" value="$LOCALIZE[552]"/>
			<param name="x2" value="880"/>
			<param name="x3" value="1190"/>
			<param name="align3" value="right"/>
			<param name="plot_w" value="1220"/>
			<param name="empty_label" value="$ADDON[skin.aeon.fuse 32357]"/>
		</include>
'''


def rw(name, fn):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('aeonpvrlist:', name)


def misc(s):
    if '<include name="Misc_PVRGuideList">' in s:
        return s
    i = s.index('\t<include name="Misc_PVRList">')
    j = s.index('\n\t</include>', i)
    m = re.search(r'\t\t\t<control type="grouplist">[^\n]*\$EXP\[FG_RecEmpty\][^\n]*\n', s[i:j])
    rec = m.group(0).strip() if m else ''
    return s[:i] + INC.replace('@@RECEMPTY@@', rec) + s[i:]


def channels(s):
    if 'aeonpvrlist' in s:
        return s
    t, n = CHANNELS_OLD.subn(CHANNELS_NEW, s, 1)
    if n != 1:
        raise SystemExit('aeonpvrlist: channels anchor')
    return t


def recordings(s):
    if 'aeonpvrlist' in s:
        return s
    if REC_OLD not in s:
        raise SystemExit('aeonpvrlist: recordings anchor')
    return s.replace(REC_OLD, REC_NEW, 1)


def main():
    rw('Includes_Misc.xml', misc)
    rw('MyPVRChannels.xml', channels)
    rw('MyPVRRecordings.xml', recordings)


if __name__ == '__main__':
    main()
