"""0.57.1 chipclip (user, 2026-12-06: "check the Movies showcase Commentary, chapters chips are clipping mediainfo
chips"): in Showcase 523, Wall 520, Landscape wall 521 and views 525 / 526 the status line's chips (subtitles,
chapters, commentary, version ...) are 34 tall in a grouplist 32 high, so their bottom outline was cut, right on top
of the media chips. The status line is 34 high and the media chip line moves 4 down (a 6 px gap). Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
VIEWS = {'523': (942, 978), '520': (954, 990), '521': (942, 978), '525': (942, 978), '526': (964, 1000)}


def main():
    s = open(F, encoding='utf-8').read()
    if '<!-- chipclip -->' in s:
        print('already done')
        return
    for v, (st, mt) in VIEWS.items():
        a = s.index('<include name="FG_V%s_View">' % v)
        b = s.index('\n\t</include>', a)
        t = s[a:b]
        t, n1 = re.subn(r'(<control type="grouplist">(?:<!--[^>]*-->)?<left>120</left><top>%d</top><width>\d+</width><height>)32(</height>)' % st,
                        r'\g<1>34\2', t)
        t, n2 = re.subn(r'(<control type="grouplist">(?:<!--[^>]*-->)?<left>120</left><top>)%d(</top>)' % mt, r'\g<1>%d\2' % (mt + 4), t)
        print(v, 'status lines', n1, 'media lines', n2)
        assert n1 >= 1 and n2 >= 1
        t = t.replace('<include name="FG_V%s_View">' % v, '<include name="FG_V%s_View"><!-- chipclip -->' % v, 1)
        s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)


if __name__ == '__main__':
    main()
