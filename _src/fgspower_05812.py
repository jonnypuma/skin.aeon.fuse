# -*- coding: utf-8 -*-
"""0.58.12 the Power menu (DialogButtonMenu.xml, shutdownmenu) in the Fused Glass style's dialog model (user,
2026-12-21: "Yes, fix it" - the Fusion Power menu was still the small glass card with the plain Fused Glass white
focus bar, its text 12 px in from the bar, and Home's pager dots showing through it).

Fusion now draws it like the context menu and Yes / No: full screen over FGS_DlgBack, POWER top left, the clock box,
the power icon in the icon column, rows of 70 at 810-1560 under the faint rules, the focus Edge + Frost
(fg/fgs_bar_fr.png tinted FGS_FocusTint, white ink, text 36 px in like FGS_DlgRow), the key hint bottom left.
Every other look keeps the card (Power_Classic). The items live once, in Power_Items, used by both lists (id 9000).

0.59.0 (the user, 2026-12-22): the press effect on OK. The rows are a list, not buttons, so every item first sets
aeon.press to "power" and Fusion's focused row plays the animation; the card of the other looks has none.

Run from anywhere. Repeatable: the blocks between the fgspower markers are rewritten."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
PRESS = '<onclick>SetProperty(aeon.press,power,home)</onclick>'
M0, M1 = '<!-- fgspower -->', '<!-- /fgspower -->'


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, t):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='\n').write(t)


def put(text, block, anchor):
    """replace the marked block, or insert it before anchor (once)"""
    new = '\t' + M0 + '\n' + block + '\t' + M1 + '\n'
    if M0 in text:
        i = text.index('\t' + M0)
        j = text.index(M1, i) + len(M1) + 1
        return text[:i] + new + text[j:]
    assert text.count(anchor) == 1, anchor
    return text.replace(anchor, new + anchor)


FGS_POWER = '''	<include name="FGS_Power">
		<control type="group">
			<include>FGS_DlgBack</include>
			<include>Aeon_ClockBox</include>
			<include content="FGS_DlgHeader"><param name="label" value="$LOCALIZE[31022]"/></include>
			<!-- the icon column (360-810): the power sign, where the context menu has the poster -->
			<control type="image"><left>537</left><top>230</top><width>96</width><height>96</height><aspectratio>keep</aspectratio><texture colordiffuse="b3ffffff">aeon/icons/power.png</texture></control>
			<control type="image"><left>810</left><top>180</top><width>750</width><height>1</height><texture colordiffuse="12ffffff">common/white.png</texture></control>
			<control type="list" id="9000">
				<left>810</left><top>181</top><width>750</width><height>560</height>
				<onup>9000</onup><ondown>9000</ondown><onleft>noop</onleft><onright>noop</onright>
				<scrolltime tween="cubic" easing="out">200</scrolltime>
				<itemlayout width="750" height="70">
					<control type="image"><left>0</left><top>0</top><width>750</width><height>70</height><texture border="2,0,0,2">fg/fgs_rowdiv.png</texture></control>
					<control type="label"><left>36</left><top>0</top><width>440</width><height>70</height><aligny>center</aligny><font>uc_st_ui_24_semibold</font><textcolor>66ffffff</textcolor><selectedcolor>66ffffff</selectedcolor><label>$INFO[ListItem.Label]</label></control>
					<control type="label"><left>390</left><top>0</top><width>324</width><height>70</height><align>right</align><aligny>center</aligny><font>st_small_20</font><textcolor>59ffffff</textcolor><selectedcolor>59ffffff</selectedcolor><label>$INFO[ListItem.Label2]</label></control>
				</itemlayout>
				<focusedlayout width="750" height="70">
					<control type="image"><left>0</left><top>0</top><width>750</width><height>70</height><texture border="2,0,0,2">fg/fgs_rowdiv.png</texture><visible>!Control.HasFocus(9000)</visible></control>
					<control type="group"><left>0</left><top>0</top><width>750</width><height>70</height>
						<!-- press effect on OK (press_0582.py does buttons only): the item's first onclick sets aeon.press -->
						<animation type="Conditional" condition="String.IsEqual(Window(Home).Property(aeon.press),power) + !Skin.HasSetting(aeon.reducemotion)" reversible="false"><effect type="zoom" start="100" end="94" center="auto" time="70" tween="sine" easing="out"/><effect type="zoom" start="100" end="106.4" center="auto" time="130" delay="70" tween="cubic" easing="out"/></animation>
						<control type="image"><left>0</left><top>0</top><width>750</width><height>70</height><texture border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texture><visible>Control.HasFocus(9000)</visible><include>FGS_RowAnim</include></control>
						<control type="label"><left>36</left><top>0</top><width>440</width><height>70</height><aligny>center</aligny><font>uc_st_ui_24_semibold</font><textcolor>ffffffff</textcolor><selectedcolor>ffffffff</selectedcolor><label>$INFO[ListItem.Label]</label></control>
						<control type="label"><left>390</left><top>0</top><width>324</width><height>70</height><align>right</align><aligny>center</aligny><font>st_small_20</font><textcolor>ccffffff</textcolor><selectedcolor>ccffffff</selectedcolor><label>$INFO[ListItem.Label2]</label></control>
					</control>
				</focusedlayout>
				<include>Power_Items</include>
			</control>
			<include content="FGS_DlgHint"><param name="label" value="$ADDON[skin.aeon.fuse 32692]"/></include>
		</control>
	</include>
'''


def main():
    w = rd('DialogButtonMenu.xml')
    if 'Power_Classic' not in w:
        i = w.index('\t<controls>\n') + len('\t<controls>\n')
        j = w.index('\t</controls>')
        body = w[i:j]
        c0 = body.index('\t\t\t\t<content>\n')
        c1 = body.index('\t\t\t\t</content>\n') + len('\t\t\t\t</content>\n')
        items = body[c0:c1]
        classic = body[:c0] + '\t\t\t\t<include>Power_Items</include>\n' + body[c1:]
        d = rd('Includes_Dialogs.xml')
        blk = ('\t<include name="Power_Items">\n' + re.sub(r'^\t\t', '', items, flags=re.M) + '\t</include>\n'
               '\t<include name="Power_Classic">\n' + classic + '\t</include>\n')
        d = put(d, blk, '\t<include name="Dlg_IndexListLayout">')
        wr('Includes_Dialogs.xml', d)
        w = (w[:i] + '\t\t<include condition="!$EXP[FGS]">Power_Classic</include>\n'
             '\t\t<include condition="$EXP[FGS]">FGS_Power</include>' + M0 + '\n' + w[j:])
        w = w.replace('numbered Index list.', 'numbered Index list (Power_Classic); the Fused Glass style\n\tdraws FGS_Power (_src/fgspower_05812.py).')
        wr('DialogButtonMenu.xml', w)
    d = rd('Includes_Dialogs.xml')
    i = d.index('\t<include name="Power_Items">')
    j = d.index('\t</include>', i)
    items = d[i:j]
    if PRESS not in items:
        items = re.sub(r'(<item>(?:(?!<onclick>).)*?)(<onclick>)', lambda m: m.group(1) + PRESS + '\n\t\t\t\t' + m.group(2), items, flags=re.S)
        wr('Includes_Dialogs.xml', d[:i] + items + d[j:])
    f = rd('Includes_Fused.xml')
    f = put(f, FGS_POWER, '\t<include name="FGS_DlgBack">')
    wr('Includes_Fused.xml', f)
    print('fgspower done')


if __name__ == '__main__':
    main()
