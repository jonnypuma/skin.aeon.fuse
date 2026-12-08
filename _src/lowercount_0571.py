"""0.57.1 lowercount (user, 2026-12-06, "fix them all" on the info panel rule boards): counts in the Fused Glass facts
lines and row grey lines read "10 seasons", "8 episodes", "1 season" as the rule writes them, not Kodi's capitalised
"10 Seasons" / "8 Episodes" (strings 33054 / 20360 / 20373). The skin's own count words are used: 32344 seasons,
32343 season, 32319 episodes, 32318 episode (translated in every language; German keeps its capitals).
Only inside the FG_L<id>_Seasons / _Meta / _Meta1 / _Grey variables and the rows' grey line FG_L_RowSub. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
REPL = (
    ('1 $LOCALIZE[20373]', '1 $ADDON[skin.aeon.fuse 32343]'),
    (', $LOCALIZE[33054]]', ', $ADDON[skin.aeon.fuse 32344]]'),
    (',, $LOCALIZE[20360]]', ',, $ADDON[skin.aeon.fuse 32319]]'),
    (', $LOCALIZE[20360]]', ', $ADDON[skin.aeon.fuse 32319]]'),
)


def main():
    s = open(F, encoding='utf-8').read()
    n = 0
    out, pos = [], 0
    for m in re.finditer(r'\t<variable name="FG_L(?:\d+_(?:Seasons|Meta|Meta1|Grey\w*)|_RowSub)">.*?</variable>', s, re.S):
        body = m.group(0)
        new = body
        for a, b in REPL:
            new = new.replace(a, b)
        if new != body:
            n += 1
        out.append(s[pos:m.start()] + new)
        pos = m.end()
    s = ''.join(out) + s[pos:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('variables changed', n)


if __name__ == '__main__':
    main()
