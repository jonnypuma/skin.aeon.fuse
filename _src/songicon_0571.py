"""0.57.1 songicon (user, canvas note on Album list 532: "let's use the song icon instead of tracks label in general
for all views", again 2026-12-06: "screenshot still says i.e. "10 tracks" instead of "10 <song icon>""): the album
facts lines of the Fused Glass music views (FG_M_Meta in 513 / 530 / 531 / 532 / 534, the Song list's album block in
533) wrote "11 tracks"; for albums each such label is now a horizontal grouplist: year, "· 11", the song icon (the
rows' aeon/icons/music.png), "· 45 min · Punk". Other content (artists, songs) keeps the label. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
VARS = '''	<variable name="FG_M_MetaRest">
		<value>$VAR[FG_M_Len]$VAR[FG_M_Type]$INFO[ListItem.Genre,  ·  ,]</value>
	</variable>
'''


def group(m, count, rest, vis):
    """a grouplist in the label's place: year · count <icon> rest"""
    left, top, width, height, align, font, col = m
    gl_align = '<align>center</align>' if align == 'center' else ''
    icon_top = (int(height) - 20) // 2
    lab = ('<control type="label"><width min="1" max="%s">auto</width><height>%s</height><aligny>center</aligny><font>%s</font>'
           '<textcolor>%s</textcolor><label>%%s</label>%%s</control>' % (width, height, font, col))
    return ('<control type="grouplist"><!-- songicon --><left>%s</left><top>%s</top><width>%s</width><height>%s</height>'
            '<orientation>horizontal</orientation><itemgap>6</itemgap><usecontrolcoords>true</usecontrolcoords>%s<visible>%s</visible>'
            % (left, top, width, height, gl_align, vis)
            + lab % ('$INFO[ListItem.Year]', '')
            + lab % ('$INFO[%s,  ·  ,]' % count, '<visible>!String.IsEmpty(%s)</visible>' % count)
            + '<control type="image"><top>%d</top><width>20</width><height>20</height><aspectratio>keep</aspectratio>'
              '<texture colordiffuse="%s">aeon/icons/music.png</texture><visible>!String.IsEmpty(%s)</visible></control>' % (icon_top, col, count)
            + lab % (rest, '')
            + '</control>')


LABEL = re.compile(r'<control type="label"><left>(\d+)</left><top>(\d+)</top><width>(\d+)</width><height>(\d+)</height>'
                   r'<align>(\w+)</align><aligny>center</aligny><font>([^<]+)</font><textcolor>([^<]+)</textcolor>'
                   r'(?:<selectedcolor>[^<]*</selectedcolor>)?<label>(%s)</label>(?:<visible>([^<]*)</visible>)?</control>')


def main():
    s = open(F, encoding='utf-8').read()
    if '<!-- songicon -->' in s:
        print('already done')
        return
    a = s.index('\t<variable name="FG_M_Meta">')
    s = s[:a] + VARS + s[a:]
    n = 0

    def rep_meta(m):
        nonlocal n
        vis = m.group(9)
        if vis == 'Container.Content(artists)':
            return m.group(0)
        n += 1
        base = m.group(0)
        newvis = '[%s] + !Container.Content(albums)' % vis if vis else '!Container.Content(albums)'
        if vis:
            base = base.replace('<visible>%s</visible>' % vis, '<visible>%s</visible>' % newvis)
        else:
            base = base.replace('</label></control>', '</label><visible>%s</visible></control>' % newvis)
        return base + group(m.groups()[:7], 'Window(Home).Property(aeon.tc.focus)', '$VAR[FG_M_MetaRest]', 'Container.Content(albums)')
    s = LABEL.sub(lambda m: rep_meta(m), s.replace('\x00', '')) if False else re.sub(LABEL.pattern % re.escape('$VAR[FG_M_Meta]'), rep_meta, s)
    print('FG_M_Meta labels', n)
    # 533: the album block
    pat = LABEL.pattern % re.escape('$INFO[ListItem.Year]$VAR[FG_M_533Tracks]$VAR[FG_M_533Len]$INFO[ListItem.Genre,  ·  ,]')
    m = re.search(pat, s)
    assert m, '533 label'
    vis = m.group(9) or 'true'
    g = group(m.groups()[:7], 'Container(533).NumItems', '$VAR[FG_M_533Len]$INFO[ListItem.Genre,  ·  ,]', vis)
    s = s[:m.start()] + g + s[m.end():]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('533 ok')


if __name__ == '__main__':
    main()
