"""0.57.1 wallfacts (user, 2026-12-06, "fix them all" on the info panel rule boards): the Fused Glass walls (Wall 520,
Landscape wall 521) and views 525 / 526 get what Showcase 523 got in showcasew / showstatus / showfacts_0571, since their info card is
built the same way:
- one facts line: rating sources, then year · certificate · run time (seasons / episodes / films) on the ratings line;
- the line under it: "Ends 12:20", the mark and the status ("0·05 left", "0 of 176 episodes watched");
- the status line (version, subtitles / chapters / commentary chips) and the media chips end at the left column's
  edge (x 692) instead of running under the plot (x 716).
New variables FG_L<id>_Meta1 / FG_L<id>_Ends. Run after the library generators. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
VIEWS = {'520': (886, 920, 954, 990), '521': (874, 908, 942, 978), '525': (874, 908, 942, 978), '526': (896, 930, 964, 1000)}    # ratings, year, status, media lines


def span(s, start):
    d = 0
    for m in re.finditer(r'<control\b|</control>', s[start:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return start + m.end()


def one(s, tag, tops):
    rt, yt, st, mt = tops
    L = 'Container(%s).ListItem' % tag
    MOV = 'String.IsEqual(%s.DBType,movie) | String.IsEqual(%s.DBType,episode) | String.IsEqual(%s.DBType,musicvideo)' % (L, L, L)
    SHOW = 'String.IsEqual(%s.DBType,tvshow) | String.IsEqual(%s.DBType,season) | String.IsEqual(%s.DBType,set)' % (L, L, L)
    TYPES = '[%s] | [%s]' % (MOV, SHOW)
    ANYRATE = '[$EXP[Aeon_RH_imdb] | $EXP[Aeon_RH_tmdb] | $EXP[Aeon_RH_rt] | !String.IsEmpty(%s.Rating)] + $EXP[Aeon_VORat] + $EXP[Aeon_Rate_lib]' % L
    ENDS = '$INFO[%s.EndTimeResume,  ·  $LOCALIZE[31030] ,]' % L
    if 'FG_L%s_Meta1' % tag in s:
        return s, False
    # variables
    a = s.index('\t<variable name="FG_L%s_Meta">' % tag)
    b = s.index('</variable>\n', a) + len('</variable>\n')
    meta = s[a:b]
    assert ENDS in meta, tag
    meta1 = meta.replace('name="FG_L%s_Meta"' % tag, 'name="FG_L%s_Meta1"' % tag).replace(ENDS, '')
    ends = ('\t<variable name="FG_L%s_Ends">\n\t\t<value condition="%s">$INFO[%s.EndTimeResume,$LOCALIZE[31030] ,]</value>\n\t</variable>\n'
            % (tag, MOV, L))
    s = s[:b] + meta1 + ends + s[b:]
    a = s.index('<include name="FG_V%s_View">' % tag)
    b = s.index('\n\t</include>', a)
    t = s[a:b]
    # status and media lines end at the left column (x 692)
    for top in (st, mt):
        for h in ('32', '36'):
            o = '<control type="grouplist"><left>120</left><top>%d</top><width>1452</width><height>%s</height>' % (top, h)
            t = t.replace(o, o.replace('<width>1452</width>', '<width>572</width>'))
    # the status line: take the mark and the status out (they move to the year line)
    k = t.index('<control type="grouplist"><left>120</left><top>%d</top><width>572</width><height>32</height>'
                '<orientation>horizontal</orientation><itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords>'
                '<visible>%s</visible>' % (st, TYPES))
    e = span(t, k)
    g = t[k:e]
    mk = g.index('<control type="group"><width>28</width><height>32</height><visible>[$EXP[FG_L%s_Ring]' % tag)
    mark = g[mk:span(g, mk)]
    g = g[:mk] + g[mk + len(mark):]
    st1 = g.index('<label>$VAR[FG_L%s_Status]</label></control>' % tag) + len('<label>$VAR[FG_L%s_Status]</label></control>' % tag)
    st0 = g.rindex('<control type="label">', 0, st1)
    status = g[st0:st1]
    g = g[:st0] + g[st1:]
    t = t[:k] + g + t[e:]
    # the ratings line: " · " and year · certificate · run time after the ratings
    k = t.index('<control type="grouplist"><left>120</left><top>%d</top><width>560</width>' % rt)
    e = span(t, k)
    g = t[k:e].replace('<width>560</width>', '<width>572</width>', 1)
    add = ('<control type="label"><width min="10" max="40">auto</width><height>32</height><aligny>center</aligny><font>lb_ui_22</font>'
           '<textcolor>80ffffff</textcolor><label>·</label><visible>%s</visible></control>'
           '<control type="label"><width min="10" max="560">auto</width><height>32</height><aligny>center</aligny><font>lb_ui_22</font>'
           '<textcolor>ccffffff</textcolor><label>$VAR[FG_L%s_Meta1]</label></control>' % (ANYRATE, tag))
    g = g[:-len('</control>')] + add + '</control>'
    t = t[:k] + g + t[e:]
    # the year line (with and without the clear logo): "Ends", spacer, mark, status
    spacer = ('<control type="image"><width>6</width><height>32</height><texture></texture>'
              '<visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible></control>' % (L, MOV))
    pat = re.compile(r'<control type="label"><left>120</left><top>%d</top><width>560</width><height>32</height>'
                     r'(<align>left</align><aligny>center</aligny><font>lb_ui_22</font><textcolor>ccffffff</textcolor>'
                     r'<selectedcolor>ccffffff</selectedcolor>)<label>\$VAR\[FG_L%s_Meta\]</label><visible>(.*?)</visible></control>' % (yt, tag))

    def rep(m):
        return ('<control type="grouplist"><!-- wallfacts --><left>120</left><top>%d</top><width>572</width><height>32</height>'
                '<orientation>horizontal</orientation><itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords><visible>%s</visible>'
                '<control type="label"><width min="10" max="560">auto</width><height>32</height>%s<label>$VAR[FG_L%s_Ends]</label>'
                '<visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible></control>%s%s%s</control>'
                % (yt, m.group(2), m.group(1), tag, L, MOV, spacer, mark, status.replace('</control>', '<visible>%s</visible></control>' % TYPES)))
    t, n = pat.subn(rep, t)
    assert n == 2, (tag, n)
    return s[:a] + t + s[b:], True


def main():
    s = open(F, encoding='utf-8').read()
    for tag, tops in VIEWS.items():
        s, done = one(s, tag, tops)
        print(tag, 'changed' if done else 'already done')
    open(F, 'w', encoding='utf-8', newline='').write(s)


if __name__ == '__main__':
    main()
