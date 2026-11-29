"""0.56.58 profflush: Profiles in Aeon / Aeon Glass - the dark card is the list's own width (560 .. 1640), so the focus
bar meets both its edges (it sat 20 px in from the left edge and 160 px short of the right). Repeatable."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'SettingsProfile.xml')
s = open(F, encoding='utf-8').read()
o = '''		<control type="group">
			<left>540</left>
			<top>content_top</top>
			<width>1260</width>
			<height>848</height>
			<include>AG_CardDense</include>
			<visible>!$EXP[Aeon_FGlass]</visible>'''
w = '''		<control type="group"><!-- 0.56.58 profflush: the list's own width, the focus bar flush with both edges -->
			<left>560</left>
			<top>content_top</top>
			<width>1080</width>
			<height>848</height>
			<include>AG_CardDense</include>
			<visible>!$EXP[Aeon_FGlass]</visible>'''
if o in s:
    s = s.replace(o, w, 1)
    open(F, 'w', encoding='utf-8', newline='').write(s)
assert w in s
print('ok')
