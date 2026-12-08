"""0.57.1 showstatus (user, 2026-12-05, mockup mockups/showcase-status "Yes, build it"): Fused Glass Showcase (523) info
card. The watched mark and the status text ("Unwatched", "45 m left", "3 of 8 episodes watched") move from the status
line (942) to the end of the year line (908: "1996 · R · 1h 44m · Ends 22:01  ● Unwatched"), so the status line keeps
only the version name and the subtitles / chapters / commentary chips, which then fit before the plot (showcasew
narrowed that line to 572 and COMMENTARY was cut in half).
Both year-line labels (with and without the clear logo) become a grouplist: the year text, a 6 px spacer, the mark,
the status. Only films, episodes and music videos: a show's / season's / set's status ("0 of 176 episodes watched",
box shot 2026-12-06) is too long for the year line and stays on the status line, which has no chips for them.
Run after the library generators and showcasew_0571. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
TYPES = ('[String.IsEqual(Container(523).ListItem.DBType,movie) | String.IsEqual(Container(523).ListItem.DBType,episode)'
         ' | String.IsEqual(Container(523).ListItem.DBType,musicvideo)] | [String.IsEqual(Container(523).ListItem.DBType,tvshow)'
         ' | String.IsEqual(Container(523).ListItem.DBType,season) | String.IsEqual(Container(523).ListItem.DBType,set)]')
MOV = ('String.IsEqual(Container(523).ListItem.DBType,movie) | String.IsEqual(Container(523).ListItem.DBType,episode)'
       ' | String.IsEqual(Container(523).ListItem.DBType,musicvideo)')
SHOW = ('String.IsEqual(Container(523).ListItem.DBType,tvshow) | String.IsEqual(Container(523).ListItem.DBType,season)'
        ' | String.IsEqual(Container(523).ListItem.DBType,set)')


def span(s, start):
    d = 0
    for m in re.finditer(r'<control\b|</control>', s[start:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return start + m.end()


def main():
    s = open(F, encoding='utf-8').read()
    a = s.index('<include name="FG_V523_View">')
    b = s.index('\n\t</include>', a)
    t = s[a:b]
    if '<!-- showstatus -->' in t:
        print('already done')
        return
    # the status line (the grouplist shown for library types)
    g = t.index('<control type="grouplist"><left>120</left><top>942</top><width>572</width><height>32</height>'
                '<orientation>horizontal</orientation><itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords>'
                '<visible>%s</visible>' % TYPES)
    ge = span(t, g)
    gl = t[g:ge]
    mk0 = gl.index('<control type="group"><width>28</width><height>32</height><visible>[$EXP[FG_L523_Ring]')
    mark = gl[mk0:span(gl, mk0)]
    st1 = gl.index('<label>$VAR[FG_L523_Status]</label></control>') + len('<label>$VAR[FG_L523_Status]</label></control>')
    st0 = gl.rindex('<control type="label">', 0, st1)
    status = gl[st0:st1]
    assert '$VAR[FG_L523_Status]' in status, status
    # shows / seasons / sets keep mark + status on this line
    gl = gl.replace(mark, mark.replace('</visible>', '</visible><visible>%s</visible>' % SHOW, 1))
    gl = gl.replace(status, status.replace('</control>', '<visible>%s</visible></control>' % SHOW))
    t = t[:g] + gl + t[ge:]
    # on the year line: films, episodes, music videos
    mark = mark.replace('</visible>', '</visible><visible>%s</visible>' % MOV, 1)
    status = status.replace('</control>', '<visible>%s</visible></control>' % MOV)
    spacer = '<control type="image"><width>6</width><height>32</height><texture></texture><visible>%s</visible></control>' % MOV
    # the year line: label -> grouplist (year text, spacer, mark, status)
    pat = re.compile(r'<control type="label"><left>120</left><top>908</top><width>560</width><height>32</height>'
                     r'(<align>left</align><aligny>center</aligny><font>lb_ui_22</font><textcolor>ccffffff</textcolor>'
                     r'<selectedcolor>ccffffff</selectedcolor><label>\$VAR\[FG_L523_Meta\]</label>)<visible>(.*?)</visible></control>')

    def rep(m):
        return ('<control type="grouplist"><!-- showstatus --><left>120</left><top>908</top><width>572</width><height>32</height>'
                '<orientation>horizontal</orientation><itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords>'
                '<visible>%s</visible>'
                '<control type="label"><width min="10" max="560">auto</width><height>32</height>%s</control>'
                '%s%s%s</control>' % (m.group(2), m.group(1), spacer, mark, status))
    t, n = pat.subn(rep, t)
    assert n == 2, n
    s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('year lines', n)


if __name__ == '__main__':
    main()
