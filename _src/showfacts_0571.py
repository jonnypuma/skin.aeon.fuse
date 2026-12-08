"""0.57.1 showfacts (user, 2026-12-06, "fix them all" on the info panel rule boards): Fused Glass Showcase (523), one
facts line as the rule has it: the rating sources, then year · certificate · run time (shows: seasons; seasons:
episodes; sets: films) on the ratings line (874); the line under it (908) says "Ends 22:01" (films, episodes, music
videos), then the mark and the status for every type ("● Unwatched", "● 0 of 176 episodes watched"), so a show's
status no longer needs its own line (942, which keeps the version and the subtitles / chapters / commentary chips).
New variables FG_L523_Meta1 (FG_L523_Meta without "Ends") and FG_L523_Ends.
Run after showcasew_0571 and showstatus_0571. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
L = 'Container(523).ListItem'
MOV = ('String.IsEqual(%s.DBType,movie) | String.IsEqual(%s.DBType,episode) | String.IsEqual(%s.DBType,musicvideo)' % (L, L, L))
SHOW = ('String.IsEqual(%s.DBType,tvshow) | String.IsEqual(%s.DBType,season) | String.IsEqual(%s.DBType,set)' % (L, L, L))
ANYRATE = ('[$EXP[Aeon_RH_imdb] | $EXP[Aeon_RH_tmdb] | $EXP[Aeon_RH_rt] | !String.IsEmpty(%s.Rating)] + $EXP[Aeon_VORat] + $EXP[Aeon_Rate_lib]' % L)
ENDS = '$INFO[%s.EndTimeResume,  ·  $LOCALIZE[31030] ,]' % L


def span(s, start):
    d = 0
    for m in re.finditer(r'<control\b|</control>', s[start:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return start + m.end()


def main():
    s = open(F, encoding='utf-8').read()
    if 'FG_L523_Meta1' in s:
        print('already done')
        return
    # variables
    a = s.index('\t<variable name="FG_L523_Meta">')
    b = s.index('</variable>\n', a) + len('</variable>\n')
    meta = s[a:b]
    assert meta.count(ENDS) == 3, meta.count(ENDS)
    meta1 = meta.replace('name="FG_L523_Meta"', 'name="FG_L523_Meta1"').replace(ENDS, '')
    ends = ('\t<variable name="FG_L523_Ends">\n\t\t<value condition="%s">$INFO[%s.EndTimeResume,$LOCALIZE[31030] ,]</value>\n\t</variable>\n'
            % (MOV, L))
    s = s[:b] + meta1 + ends + s[b:]
    a = s.index('<include name="FG_V523_View">')
    b = s.index('\n\t</include>', a)
    t = s[a:b]
    # 1. the ratings line: " · " and year · certificate · run time after the ratings
    k = t.index('<control type="grouplist"><left>120</left><top>874</top><width>560</width>')
    e = span(t, k)
    g = t[k:e]
    g = g.replace('<width>560</width>', '<width>572</width>', 1)
    add = ('<control type="label"><width min="10" max="40">auto</width><height>32</height><aligny>center</aligny><font>lb_ui_22</font>'
           '<textcolor>80ffffff</textcolor><label>·</label><visible>%s</visible></control>'
           '<control type="label"><width min="10" max="560">auto</width><height>32</height><aligny>center</aligny><font>lb_ui_22</font>'
           '<textcolor>ccffffff</textcolor><label>$VAR[FG_L523_Meta1]</label></control>' % ANYRATE)
    g = g[:-len('</control>')] + add + '</control>'
    t = t[:k] + g + t[e:]
    # 2. the line under it: "Ends 22:01", then mark + status for every type
    n, pos = 0, 0
    while '<control type="grouplist"><!-- showstatus -->' in t[pos:]:
        k = t.index('<control type="grouplist"><!-- showstatus -->', pos)
        e = span(t, k)
        g = t[k:e]
        g = g.replace('<label>$VAR[FG_L523_Meta]</label></control>',
                      '<label>$VAR[FG_L523_Ends]</label><visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible></control>' % (L, MOV), 1)
        g = g.replace('<texture></texture><visible>%s</visible>' % MOV,
                      '<texture></texture><visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible>' % (L, MOV))
        g = g.replace('<visible>%s</visible>' % MOV, '')       # mark and status: every type
        t = t[:k] + g + t[e:]
        pos = k + len(g)
        n += 1
    assert n == 2, n
    # 3. the status line (942): shows / seasons / sets no longer have their mark + status there
    k = t.index('<control type="grouplist"><left>120</left><top>942</top>')
    e = span(t, k)
    g = t[k:e]
    mk = g.index('<control type="group"><width>28</width><height>32</height><visible>[$EXP[FG_L523_Ring]')
    g = g[:mk] + g[span(g, mk):]
    st1 = g.index('<label>$VAR[FG_L523_Status]</label><visible>%s</visible></control>' % SHOW)
    st0 = g.rindex('<control type="label">', 0, st1)
    g = g[:st0] + g[st1 + len('<label>$VAR[FG_L523_Status]</label><visible>%s</visible></control>' % SHOW):]
    assert 'FG_L523_Status' not in g and 'FG_L523_Ring' not in g
    t = t[:k] + g + t[e:]
    s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('ok')


if __name__ == '__main__':
    main()
