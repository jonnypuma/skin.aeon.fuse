"""0.56.58 bookmarks: Aeon / Aeon Glass chapters & bookmarks - five whole thumbs from the button row's left edge to the
playing time's right edge (no half thumb cut at the screen side) and a hairline round every thumb, so a black chapter
frame still reads as a card. OSD_BookmarkItem takes the thumb size as params (Fused Glass keeps 320 x 180). Repeatable."""
import os
X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
O = os.path.join(X, 'Includes_OSD.xml')
P = os.path.join(X, 'Includes_FusedPlayer.xml')

o = open(O, encoding='utf-8').read()
a = o.index('<include name="OSD_BookmarkItem">'); b = o.index('\n\t</include>', a)
it = o[a:b]
if 'name="tw"' not in it:
    it = it.replace('<param name="label_color">$VAR[AG_Ink2]</param>',
                    '<param name="label_color">$VAR[AG_Ink2]</param>\n\t\t<param name="tw">320</param>\n\t\t<param name="th">180</param>'
                    '\n\t\t<param name="ly">206</param>\n\t\t<param name="ly2">238</param>')
    it = it.replace('<width>320</width>', '<width>$PARAM[tw]</width>').replace('<height>180</height>', '<height>$PARAM[th]</height>')
    it = it.replace('<top>206</top>', '<top>$PARAM[ly]</top>').replace('<top>238</top>', '<top>$PARAM[ly2]</top>')
    it = it.replace('<control type="image"><left>8</left><top>12</top><width>320</width><height>180</height><texture border="16" colordiffuse="4dffffff">fg/e16.png</texture>',
                    '<control type="image"><left>8</left><top>12</top><width>$PARAM[tw]</width><height>$PARAM[th]</height><texture border="16" colordiffuse="4dffffff">fg/e16.png</texture>')
    edge = ('\n\t\t\t<!-- 0.56.58 bookmarks: Aeon / Aeon Glass hairline round the thumb (a black chapter frame still reads as a card) -->'
            '\n\t\t\t<control type="image"><left>8</left><top>12</top><width>$PARAM[tw]</width><height>$PARAM[th]</height>'
            '<texture border="10" colordiffuse="33ffffff">common/rect_outline_1.png</texture><visible>!$EXP[Aeon_FGlass]</visible></control>')
    k = it.index('\t\t\t<control type="label">\n\t\t\t\t<left>8</left>\n\t\t\t\t<top>$PARAM[ly]</top>')
    it = it[:k].rstrip('\n') + edge + '\n' + it[k:]
    assert '<width>320</width>' not in it and '<height>180</height>' not in it, it
    o = o[:a] + it + o[b:]
    open(O, 'w', encoding='utf-8', newline='').write(o)

p = open(P, encoding='utf-8').read()
a = p.index('<include name="OSD_Bookmarks_Classic">'); b = p.index('\n\t</include>', a)
c = p[a:b]
if '0.56.58 bookmarks' not in c:
    c = c.replace('''			<width>1816</width>
			<height>290</height>''', '''			<width>1830</width><!-- 0.56.58 bookmarks: five whole 366 px cells, thumbs 60 .. 1860 -->
			<height>290</height>''')
    c = c.replace('<itemlayout width="344" height="290">', '<itemlayout width="366" height="290">')
    c = c.replace('<focusedlayout width="344" height="290">', '<focusedlayout width="366" height="290">')
    prm = '\n\t\t\t\t\t<param name="tw" value="336"/><param name="th" value="189"/><param name="ly" value="215"/><param name="ly2" value="247"/>'
    c = c.replace('<param name="label_color" value="99ffffff"/>', '<param name="label_color" value="99ffffff"/>' + prm)
    c = c.replace('<param name="label_color" value="ffffffff"/>', '<param name="label_color" value="ffffffff"/>' + prm)
    c = c.replace('''					<width>320</width>
					<height>180</height>
					<visible>Control.HasFocus(11)</visible>''', '''					<width>336</width>
					<height>189</height>
					<visible>Control.HasFocus(11)</visible>''')
    c = c.replace('<control type="image"><left>-4</left><top>-4</top><width>328</width><height>188</height>',
                  '<control type="image"><left>-4</left><top>-4</top><width>344</width><height>197</height>')
    assert c.count('name="tw" value="336"') == 2 and '<width>1830</width>' in c and 'width="366"' in c
    p = p[:a] + c + p[b:]
    open(P, 'w', encoding='utf-8', newline='').write(p)
p = open(P, encoding='utf-8').read()
old = '<include condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">AG_FocusFrameAlways</include>'
new = ('<control type="image"><left>-4</left><top>-4</top><width>344</width><height>197</height><texture border="8" '
       'colordiffuse="$VAR[AG_Accent]">common/aeon_outline_sq.png</texture><visible>Skin.HasSetting(aeon.vglass) + '
       '!Skin.HasSetting(aeon.fglass)</visible></control><!-- 0.56.58 bookmarks: Aeon Glass hard edges -->')
a = p.index('<include name="OSD_Bookmarks_Classic">'); b = p.index('\n\t</include>', a)
if old in p[a:b]:
    p = p[:a] + p[a:b].replace(old, new) + p[b:]
    open(P, 'w', encoding='utf-8', newline='').write(p)
print('ok')
