"""0.57.1 ecprog (box shots after "fix them all", 2026-12-06): Episode combined's (538) season block is 320 wide, so
"3 of 8 episodes watched  ·  1 in progress" was cut. Helper 0.3.135 now writes the two parts apart (aeon.ec.stats,
aeon.ec.prog); the stats, the in-progress line and the next airing go into one vertical grouplist (top 796), so the
next airing moves up when nothing is in progress. Repeatable."""
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
OLD = ('<control type="label"><left>120</left><top>796</top><width>320</width><height>30</height><aligny>center</aligny><font>lb_small_20</font>'
       '<textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(aeon.ec.stats)]</label></control>'
       '<control type="textbox"><left>120</left><top>828</top><width>320</width><height>60</height><font>lb_small_20</font>'
       '<textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(aeon.ec.next)]</label></control>')
NEW = ('<control type="grouplist"><!-- ecprog --><left>120</left><top>796</top><width>320</width><height>130</height><orientation>vertical</orientation>'
       '<itemgap>2</itemgap><usecontrolcoords>true</usecontrolcoords>'
       '<control type="label"><width>320</width><height>30</height><aligny>center</aligny><font>lb_small_20</font>'
       '<textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(aeon.ec.stats)]</label>'
       '<visible>!String.IsEmpty(Window(Home).Property(aeon.ec.stats))</visible></control>'
       '<control type="label"><width>320</width><height>30</height><aligny>center</aligny><font>lb_small_20</font>'
       '<textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(aeon.ec.prog)]</label>'
       '<visible>!String.IsEmpty(Window(Home).Property(aeon.ec.prog))</visible></control>'
       '<control type="textbox"><width>320</width><height>60</height><font>lb_small_20</font>'
       '<textcolor>b3ffffff</textcolor><label>$INFO[Window(Home).Property(aeon.ec.next)]</label>'
       '<visible>!String.IsEmpty(Window(Home).Property(aeon.ec.next))</visible></control></control>')


def main():
    s = open(F, encoding='utf-8').read()
    if '<!-- ecprog -->' in s:
        print('already done')
        return
    assert s.count(OLD) == 1, s.count(OLD)
    open(F, 'w', encoding='utf-8', newline='').write(s.replace(OLD, NEW))
    print('ok')


if __name__ == '__main__':
    main()
