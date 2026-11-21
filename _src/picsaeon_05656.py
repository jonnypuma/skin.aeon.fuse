# -*- coding: utf-8 -*-
"""0.56.56 Pictures view 519 "Photos" in Aeon / Aeon Glass (user's canvas note on both: "Redo in Aeon (Glass) style").
The view was drawn from the Fused Glass board in every look: list at x 90, photo panel at 1130, a thumbnail strip with an
empty focus frame, a band at the bottom. Aeon / Aeon Glass now use the frame every other Aeon window uses
(Programs, Favourites, Add-ons): Misc_MediaWindow_L draws the card at 666 with the sort row in its header and the art,
title and second line on the left (AG_GenericDetail); the list is the library list row (AG_LibListRow_L, id 519) and
the photo's date / resolution / size and camera lines sit under the title. Fused Glass keeps today's layout
(Aeon_519_FG). Include conditions are read when the window loads (a theme switch reloads the skin). Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
PICS = os.path.join(D, 'Includes_Aeon_Pics.xml')
MYPICS = os.path.join(D, 'MyPics.xml')

AEON = '''	<!-- 0.56.56 picsaeon: view 519 in Aeon / Aeon Glass, in the frame of the other Aeon windows -->
	<include name="Aeon_519_View">
		<include condition="Skin.HasSetting(aeon.fglass)">Aeon_519_FG</include>
		<include condition="!Skin.HasSetting(aeon.fglass)">Aeon_519_Aeon</include>
	</include>
	<include name="Aeon_519_Aeon">
		<control type="group">
			<visible>Control.IsVisible(519)</visible>
			<include>Anim_VisibleFade</include>
			<control type="list" id="519">
				<left>666</left>
				<top>262</top>
				<width>1134</width>
				<height>754</height>
				<onup>9000</onup>
				<ondown>Action(FirstPage)</ondown>
				<onleft>noop</onleft>
				<onright>5190</onright>
				<pagecontrol>5190</pagecontrol>
				<scrolltime tween="cubic" easing="out">200</scrolltime>
				<viewtype label="$ADDON[skin.aeon.fuse 32641]">list</viewtype>
				<itemlayout width="1134" height="76">
					<include content="AG_LibListRow_L"><param name="id" value="519"/></include>
				</itemlayout>
				<focusedlayout width="1134" height="76">
					<include content="AG_LibListRow_L"><param name="focused" value="true"/><param name="id" value="519"/></include>
				</focusedlayout>
			</control>
			<control type="scrollbar" id="5190">
				<left>1786</left>
				<top>262</top>
				<width>10</width>
				<height>754</height>
				<texturesliderbackground colordiffuse="22ffffff">common/white.png</texturesliderbackground>
				<texturesliderbar colordiffuse="66ffffff">common/white.png</texturesliderbar>
				<texturesliderbarfocus colordiffuse="$VAR[Aeon_SBFocus_L]">common/white.png</texturesliderbarfocus>
				<textureslidernib colordiffuse="66ffffff">common/white.png</textureslidernib>
				<textureslidernibfocus colordiffuse="ffffffff">common/white.png</textureslidernibfocus>
				<orientation>vertical</orientation>
				<showonepage>false</showonepage>
				<onleft>519</onleft>
				<onright>noop</onright>
				<onup>9000</onup>
				<ondown>noop</ondown>
				<onback>519</onback>
			</control>
			<!-- the photo's facts under the title (AG_GenericDetail draws art, title and the second line) -->
			<control type="group">
				<left>page_margin</left>
				<top>800</top>
				<width>500</width>
				<visible>Integer.IsGreater(Container.NumItems,0) + !Container(519).ListItem.IsFolder</visible>
				<control type="label"><left>0</left><top>0</top><width>500</width><height>32</height><aligny>center</aligny><font>lb_small_20_bold</font><textcolor>$VAR[AG_Ink]</textcolor><label>$VAR[AeonP_Facts]</label></control>
				<control type="label"><left>0</left><top>36</top><width>500</width><height>32</height><aligny>center</aligny><font>lb_ui_22</font><textcolor>$VAR[AG_Ink2]</textcolor><label>$VAR[AeonP_Cam]$INFO[Container(519).ListItem.PictureAperture,  •  f/,]$INFO[Container(519).ListItem.PictureExpTime,  •  ,]</label></control>
			</control>
		</control>
	</include>
'''


def pics(s):
    if '<include name="Aeon_519_Aeon">' in s:
        return s
    s = s.replace('\t<include name="Aeon_519_View">', '\t<include name="Aeon_519_FG">', 1)
    k = s.index('\t<include name="Aeon_519_FG">')
    return s[:k] + AEON + s[k:]


def mypics(s):
    return s.replace('<param name="hide" value="Control.IsVisible(519)"/>',
                     '<param name="hide" value="[Control.IsVisible(519) + Skin.HasSetting(aeon.fglass)]"/>', 1)


def rw(p, fn):
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('picsaeon:', os.path.basename(p))


def main():
    rw(PICS, pics)
    rw(MYPICS, mypics)


if __name__ == '__main__':
    main()
