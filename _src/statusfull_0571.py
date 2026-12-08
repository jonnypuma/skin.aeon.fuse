"""0.57.1 statusfull (user, 2026-12-06, the info panel rule boards: "why don't we have a progress bar like the rule?"; the
ring instead of the bar is fine): the status line of a film / episode / music video in progress says
"53:19 of 58:09  ·  0·05 left" as the rule has it (the time left in the rows' style, user 0.56.53), from the helper's
aeon.pf.resume (0.3.135, the item in focus; aeon.pf.rtype / aeon.pf.rid name it). Narrow panels (walls 520 / 521,
Showcase 523, Low list 527) keep the short "0·05 left", as the rule allows; Episode combined 538 has its own
aeon.ec.resume. Run after the library generators. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
SHORT = {'520', '521', '523', '527', '538'}


def main():
    s = open(F, encoding='utf-8').read()
    n = 0
    for m in list(re.finditer(r'<variable name="FG_L(\d+)_Status">\n', s)):
        tag = m.group(1)
        if tag in SHORT:
            continue
        a = s.index('<variable name="FG_L%s_Status">\n' % tag)
        b = s.index('</variable>', a)
        body = s[a:b]
        if 'aeon.pf.resume' in body:
            continue
        found = re.search(r'Integer\.IsGreater\(([^,]*?)\.PercentPlayed,0\)', body)
        if not found:                      # seasons-only views have no item in progress
            continue
        L = found.group(1)
        v = ('\t\t<value condition="Integer.IsGreater(%(L)s.PercentPlayed,0) + String.IsEqual(%(L)s.DBID,Window(Home).Property(aeon.pf.rid)) + '
             'String.IsEqual(%(L)s.DBType,Window(Home).Property(aeon.pf.rtype))">$INFO[Window(Home).Property(aeon.pf.resume)]</value>\n' % {'L': L})
        i = a + len('<variable name="FG_L%s_Status">\n' % tag)
        s = s[:i] + v + s[i:]
        n += 1
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('status variables', n)


if __name__ == '__main__':
    main()
