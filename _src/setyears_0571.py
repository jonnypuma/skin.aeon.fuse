"""0.57.1 setyears (user, 2026-12-06, "fix them all" on the info panel rule boards): a movie set's facts say the years
of its first and last film before the count, "1998 – 2005 · 2 films" (helper 0.3.135 aeon.pf.setyears for the set in
focus, aeon.pf.setid naming it). Every FG_L<id>_Meta / _Meta1 variable gets a set value with the years in front of
its own set value. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')


def main():
    s = open(F, encoding='utf-8').read()
    n = 0
    pat = re.compile(r'(\t\t)<value condition="String\.IsEqual\(([^,]*?)\.DBType,set\)">([^<]*)</value>\n')
    out, pos = [], 0
    for m in re.finditer(r'\t<variable name="FG_L\d+_(?:Meta|Meta1)">.*?</variable>', s, re.S):
        body = m.group(0)
        if 'aeon.pf.setyears' not in body:
            def rep(v):
                L = v.group(2)
                return ('%s<value condition="String.IsEqual(%s.DBType,set) + String.IsEqual(%s.DBID,Window(Home).Property(aeon.pf.setid))">'
                        '$INFO[Window(Home).Property(aeon.pf.setyears),,  ·  ]%s</value>\n%s' % (v.group(1), L, L, v.group(3), v.group(0)))
            new = pat.sub(rep, body, count=1)
            if new != body:
                n += 1
            body = new
        out.append(s[pos:m.start()] + body)
        pos = m.end()
    s = ''.join(out) + s[pos:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('variables changed', n)


if __name__ == '__main__':
    main()
