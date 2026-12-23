"""0.58.5 (user 2026-12-11): the show's status (Continuing, Ended, Cancelled ...) in the Fused Glass TV show views.

The Aeon / Aeon Glass views already show it (Aeon_ShowStatus_<id>); the Fused Glass views (both styles) did not. Each
Fused Glass view builds its TV show facts line from FG_L<id>_Seasons ("1984 · TV-PG · 10 seasons"); this adds
FG_L<id>_ShowSt (the translated words of Aeon_ShowStatus, read from that view's container) and puts it at the end of
the line: "1984 · TV-PG · 10 seasons · Ended". The logo grid (515) has no facts line and stays as it is.
0.59.0: the walls and the Low list have no room for it there; textfix_0590.py moves it to the watched line (run it after this).
Re-runnable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
WORDS = (('String.IsEqual({c}.Status,Continuing) | String.IsEqual({c}.Status,Returning Series)', 32390),
         ('String.IsEqual({c}.Status,Ended)', 32391),
         ('String.IsEqual({c}.Status,Canceled) | String.IsEqual({c}.Status,Cancelled)', 32392),
         ('String.IsEqual({c}.Status,In Production)', 32393),
         ('String.IsEqual({c}.Status,Planned)', 32394),
         ('String.IsEqual({c}.Status,Upcoming)', 32395),
         ('String.IsEqual({c}.Status,Pilot)', 32396))


def var(vid):
    c = 'Container(%s).ListItem' % vid
    vals = ''.join('\n\t\t<value condition="%s">  ·  $ADDON[skin.aeon.fuse %d]</value>' % (w.format(c=c), s) for w, s in WORDS)
    vals += '\n\t\t<value>$INFO[%s.Status,  ·  ,]</value>' % c
    return '\n\t<variable name="FG_L%s_ShowSt"><!-- 0.58.5 showstatus_0585.py -->%s\n\t</variable>' % (vid, vals)


t = open(F, encoding='utf-8').read()
ids = re.findall(r'<variable name="FG_L(\d+)_Seasons">', t)
done = []
for vid in ids:
    if 'name="FG_L%s_ShowSt"' % vid not in t:
        m = re.search(r'<variable name="FG_L%s_Seasons">.*?</variable>' % vid, t, re.S)
        t = t[:m.end()] + var(vid) + t[m.end():]
    # the TV show facts value(s): ...$VAR[FG_L<id>_Seasons]</value> on a DBType,tvshow condition
    pat = re.compile(r'(<value condition="[^"]*DBType,tvshow\)[^"]*">[^<]*\$VAR\[FG_L%s_Seasons\])(?!\$VAR\[FG_L%s_ShowSt\])' % (vid, vid))
    t, n = pat.subn(r'\1$VAR[FG_L%s_ShowSt]' % vid, t)
    done.append('%s:%d' % (vid, t.count('$VAR[FG_L%s_ShowSt]' % vid)))
open(F, 'w', encoding='utf-8', newline='').write(t)
print('showstatus: view:uses', ' '.join(done))
