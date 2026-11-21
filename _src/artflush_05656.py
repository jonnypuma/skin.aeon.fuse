# -*- coding: utf-8 -*-
"""0.56.56 Aeon / Aeon Glass generic windows (Favourites, Programs, Pictures, add-ons): the art beside the list card
(AG_GenericDetail, 500 wide at x 120) left a 46 px gap to the card at 666 (user's canvas notes on Favourites: "picture
to be flush with neighbor box", "thumb shall sit flush with the neighbor box"). Outside Fused Glass the art box is 546
wide, so wide art meets the card's edge; Fused Glass keeps its gap. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Views.xml')
OLD = '''				<width>500</width>
				<height>420</height>
				<aspectratio align="left" aligny="top">keep</aspectratio>
				<fadetime>160</fadetime>
				<texture background="true" colordiffuse="$VAR[AG_ArtDim]">$VAR[AG_RowIconLarge]</texture>
				<visible>![$EXP[Aeon_FGlass] + Window.IsActive(addonbrowser)]</visible>
			</control>'''
NEW = '''				<width>500</width>
				<height>420</height>
				<aspectratio align="left" aligny="top">keep</aspectratio>
				<fadetime>160</fadetime>
				<texture background="true" colordiffuse="$VAR[AG_ArtDim]">$VAR[AG_RowIconLarge]</texture>
				<visible>$EXP[Aeon_FGlass] + !Window.IsActive(addonbrowser)</visible>
			</control>
			<control type="image"><!-- 0.56.56 artflush: Aeon / Aeon Glass, flush with the card at 666 -->
				<left>0</left>
				<top>0</top>
				<width>546</width>
				<height>420</height>
				<aspectratio align="left" aligny="top">keep</aspectratio>
				<fadetime>160</fadetime>
				<texture background="true" colordiffuse="$VAR[AG_ArtDim]">$VAR[AG_RowIconLarge]</texture>
				<visible>!$EXP[Aeon_FGlass]</visible>
			</control>'''


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'artflush' in s:
        return
    i = s.index('<include name="AG_GenericDetail">')
    j = s.index(OLD, i)
    s = s[:j] + NEW + s[j + len(OLD):]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('artflush: Includes_Views.xml')


if __name__ == '__main__':
    main()
