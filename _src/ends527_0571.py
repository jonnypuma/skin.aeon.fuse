"""0.57.1 ends527 (box shots after "fix them all", 2026-12-06): the Low list's (527) facts line is too narrow for
"· Ends 14:20" (cut to "Ends 14"). As in Showcase 523 / the walls (showfacts / wallfacts_0571), "Ends 14:20" moves to
the front of the status line ("Ends 14:20  ○ 0·05 left"); the facts line uses FG_L527_Meta1 (Meta without Ends).
New variables FG_L527_Meta1 / FG_L527_Ends. Repeatable."""
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
L = 'Container(527).ListItem'
ENDS = '$INFO[%s.EndTimeResume,  ·  $LOCALIZE[31030] ,]' % L
MOV = 'String.IsEqual(%s.DBType,movie) | String.IsEqual(%s.DBType,episode) | String.IsEqual(%s.DBType,musicvideo)' % (L, L, L)
MARK = '<!-- 0.56.53 version on the status line -->'


def main():
    s = open(F, encoding='utf-8').read()
    if 'FG_L527_Meta1' in s:
        print('already done')
        return
    a = s.index('\t<variable name="FG_L527_Meta">')
    b = s.index('</variable>\n', a) + len('</variable>\n')
    meta = s[a:b]
    assert meta.count(ENDS) == 3, meta.count(ENDS)
    meta1 = meta.replace('name="FG_L527_Meta"', 'name="FG_L527_Meta1"').replace(ENDS, '')
    ends = ('\t<variable name="FG_L527_Ends">\n\t\t<value condition="%s">$INFO[%s.EndTimeResume,$LOCALIZE[31030] ,]</value>\n\t</variable>\n'
            % (MOV, L))
    s = s[:b] + meta1 + ends + s[b:]
    a = s.index('<include name="FG_V527_View">')
    b = s.index('\n\t</include>', a)
    t = s[a:b]
    assert t.count('<label>$VAR[FG_L527_Meta]</label>') == 2
    t = t.replace('<label>$VAR[FG_L527_Meta]</label>', '<label>$VAR[FG_L527_Meta1]</label>')
    assert t.count(MARK) == 2, t.count(MARK)
    label = ('<control type="label"><width min="10" max="300">auto</width><height>32</height><aligny>center</aligny><font>lb_ui_22</font>'
             '<textcolor>ccffffff</textcolor><label>$VAR[FG_L527_Ends]</label><visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible></control>'
             '<control type="image"><width>6</width><height>32</height><texture></texture>'
             '<visible>!String.IsEmpty(%s.EndTimeResume) + [%s]</visible></control>' % (L, MOV, L, MOV))
    t = t.replace(MARK, '<!-- ends527 -->' + label + MARK)
    s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('ok')


if __name__ == '__main__':
    main()
