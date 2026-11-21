# -*- coding: utf-8 -*-
"""0.56.56 File manager, Aeon / Aeon Glass (user's canvas notes: "gap between edge and highlight bar"): the list sat
16 px inside its card (rows 776 wide on the 820 card) for Fused Glass's inset highlight. Outside Fused Glass the list
starts at the card's edge and its rows (and focus bar) run the card's full width, like the other Aeon lists; the
scroll bar stays at the right edge over the rows. Fused Glass unchanged. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')
OLD = '''				<control type="list" id="$PARAM[list]">
					<left>16</left>
					<top>0</top>
					<width>780</width>'''
NEW = '''				<control type="list" id="$PARAM[list]">
					<include condition="$EXP[Aeon_FGlass]">FM_ListX_fg</include>
					<include condition="!$EXP[Aeon_FGlass]">FM_ListX_flush</include><!-- 0.56.56 fmflush -->
					<top>0</top>'''
OLD2 = '''					<include content="AG_ListLayout">
						<param name="width" value="776"/>
						<param name="height" value="list_row_h"/>
						<param name="list_id" value="$PARAM[list]"/>
					</include>'''
NEW2 = '''					<include content="AG_ListLayout" condition="$EXP[Aeon_FGlass]">
						<param name="width" value="776"/>
						<param name="height" value="list_row_h"/>
						<param name="list_id" value="$PARAM[list]"/>
					</include>
					<include content="AG_ListLayout" condition="!$EXP[Aeon_FGlass]">
						<param name="width" value="820"/>
						<param name="height" value="list_row_h"/>
						<param name="list_id" value="$PARAM[list]"/>
					</include>'''
DEFS = ('\t<include name="FM_ListX_fg"><left>16</left><width>780</width></include>\n'
        '\t<include name="FM_ListX_flush"><left>0</left><width>820</width></include><!-- 0.56.56 fmflush -->\n')


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'FM_ListX_flush' in s:
        return
    i = s.index('\t<include name="FM_Side">')
    j = s.index('\n\t</include>', i)
    body = s[i:j]
    if OLD not in body or OLD2 not in body:
        raise SystemExit('fmflush: anchors')
    body = body.replace(OLD, NEW, 1).replace(OLD2, NEW2, 1)
    s = s[:i] + DEFS + body + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fmflush: Includes_Misc.xml')


if __name__ == '__main__':
    main()
