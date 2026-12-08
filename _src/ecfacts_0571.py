"""0.57.1 ecfacts (user, 2026-12-06, "fix them all" on the info panel rule boards): Fused Glass Episode combined (538).
- The facts line leads with the rating sources, as every other panel: "IMDb 7.0  TMDb 5.7 · 11-11-2026 · TV-14 · 58 min";
  "Ends 12:19" moves to the front of the status line under it (the column is too narrow for both, the rule lets
  "Ends" wrap): "Ends 12:19  ◯ 53:19 of 58:09 · 0·05 left".
- The season block under the poster says what the other season views say: the show (caps), Season 3, "2026 ·
  8 episodes", "0 of 8 episodes watched · 1 in progress" (helper 0.3.135 aeon.ec.stats), the next airing.
The chips under the plot and the subtitles / chapters chips after "S3 E3" stay where the user put them (0.56.53).
New variables FG_L538_Meta1 / FG_L538_Ends. Run after the library generators and epcomb_05653. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
L = 'Container(538).ListItem'
MOV = 'String.IsEqual(%s.DBType,movie) | String.IsEqual(%s.DBType,episode) | String.IsEqual(%s.DBType,musicvideo)' % (L, L, L)
ANYRATE = '[$EXP[Aeon_RH_imdb] | $EXP[Aeon_RH_tmdb] | $EXP[Aeon_RH_rt] | !String.IsEmpty(%s.Rating)] + $EXP[Aeon_VORat] + $EXP[Aeon_Rate_lib]' % L
ENDS = '$INFO[%s.EndTimeResume,  ·  $LOCALIZE[31030] ,]' % L


def span(s, start):
    d = 0
    for m in re.finditer(r'<control\b|</control>', s[start:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return start + m.end()


def main():
    s = open(F, encoding='utf-8').read()
    if 'FG_L538_Meta1' in s:
        print('already done')
        return
    # variables
    a = s.index('\t<variable name="FG_L538_Meta">')
    b = s.index('</variable>\n', a) + len('</variable>\n')
    meta = s[a:b]
    assert meta.count(ENDS) == 3
    s = s[:b] + (meta.replace('name="FG_L538_Meta"', 'name="FG_L538_Meta1"').replace(ENDS, '') +
                 '\t<variable name="FG_L538_Ends">\n\t\t<value condition="%s">$INFO[%s.EndTimeResume,$LOCALIZE[31030] ,]</value>\n\t</variable>\n'
                 % (MOV, L)) + s[b:]
    # the rating items, as Showcase has them, for the item in focus of 538
    k = s.index('<control type="grouplist"><left>120</left><top>874</top><width>572</width>')
    e = span(s, k)
    g = s[k:e]
    items = g[g.index('<control type="image">'):g.index('<control type="label"><width min="10" max="40">auto</width>')]
    items = items.replace('Container(523)', 'Container(538)')
    assert 'Container(523)' not in items
    # 1. the facts line: ratings · date · certificate · run time
    old = ('<control type="label"><left>0</left><top>432</top><width>580</width><height>36</height><aligny>center</aligny><font>lb_ui_22</font><textcolor>e6ffffff</textcolor>\n'
           '\t\t\t\t\t<label>$VAR[FG_L538_Meta]</label></control>')
    assert s.count(old) == 1
    new = ('<control type="grouplist"><!-- ecfacts --><left>0</left><top>432</top><width>580</width><height>36</height><orientation>horizontal</orientation>'
           '<itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords>%s'
           '<control type="label"><width min="10" max="40">auto</width><height>36</height><aligny>center</aligny><font>lb_ui_22</font>'
           '<textcolor>80ffffff</textcolor><label>·</label><visible>%s</visible></control>'
           '<control type="label"><width min="10" max="580">auto</width><height>36</height><aligny>center</aligny><font>lb_ui_22</font>'
           '<textcolor>e6ffffff</textcolor><label>$VAR[FG_L538_Meta1]</label></control></control>' % (items.replace('<height>28</height>', '<height>28</height>'), ANYRATE))
    s = s.replace(old, new)
    # 2. "Ends" at the front of the status line
    k = s.index('<control type="grouplist"><left>0</left><top>478</top><width>580</width>')
    v = s.index('</visible>', k) + len('</visible>')
    s = s[:v] + ('<control type="label"><width min="10" max="200">auto</width><height>32</height><aligny>center</aligny><font>lb_ui_22</font>'
                 '<textcolor>e6ffffff</textcolor><label>$VAR[FG_L538_Ends]</label><visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible></control>'
                 '<control type="image"><width>6</width><height>32</height><texture></texture><visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible></control>'
                 % (L, MOV, L, MOV)) + s[v:]
    # 3. the season block under the poster
    old = ('<control type="label"><left>120</left><top>708</top><width>300</width><height>34</height><aligny>center</aligny><font>lb_ui_24_bold</font>'
           '<textcolor>ffffffff</textcolor><label>$INFO[Container(538).NumItems] $LOCALIZE[20360]</label></control>')
    assert s.count(old) == 1, s.count(old)
    k = s.index(old)
    e = s.index('</control>', s.index('<label>$INFO[Window(Home).Property(aeon.ec.next)]</label>', k)) + len('</control>')
    block = ('<!-- ecfacts season block -->'
             '<control type="label"><left>120</left><top>706</top><width>320</width><height>26</height><aligny>center</aligny><font>lb_cap_16</font>'
             '<textcolor>a3ffffff</textcolor><label>[UPPERCASE]$INFO[%(L)s.TVShowTitle][/UPPERCASE]</label></control>'
             '<control type="label"><left>120</left><top>732</top><width>320</width><height>34</height><aligny>center</aligny><font>lb_ui_24_bold</font>'
             '<textcolor>ffffffff</textcolor><label>$VAR[FG_EcSeasonName]</label></control>'
             '<control type="label"><left>120</left><top>766</top><width>320</width><height>30</height><aligny>center</aligny><font>lb_small_20</font>'
             '<textcolor>e6ffffff</textcolor><label>$INFO[%(L)s.Year,,  ·  ]$INFO[Container(538).NumItems] $ADDON[skin.aeon.fuse 32319]</label></control>'
             '<control type="label"><left>120</left><top>796</top><width>320</width><height>30</height><aligny>center</aligny><font>lb_small_20</font>'
             '<textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(aeon.ec.stats)]</label></control>'
             '<control type="textbox"><left>120</left><top>828</top><width>320</width><height>60</height><font>lb_small_20</font>'
             '<textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(aeon.ec.next)]</label></control>' % {'L': L})
    s = s[:k] + block + s[e:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('ok')


if __name__ == '__main__':
    main()
