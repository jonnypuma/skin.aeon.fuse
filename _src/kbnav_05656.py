# -*- coding: utf-8 -*-
"""0.56.56 Fusion keyboard: Left / Right between the suggestions (user: "i am not able to navigate between the search
results"). The library hits 9362-9364 sit inside groups in the horizontal grouplist 9361, and Kodi's grouplist does not
move between buttons nested in groups, so each suggestion button (hits 9362-9364, recent searches 9365-9367) gets its
own onleft / onright to the nearest shown neighbour. Run after _src/fgsround5_05653.py. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
IDS = [9362, 9363, 9364, 9365, 9366, 9367]


def shown(i):
    if i <= 9364:
        return '!String.IsEmpty(Window(Home).Property(aeon.kb.h%d.label))' % (i - 9361)
    return '!String.IsEmpty(Window(Home).Property(aeon.search.%d))' % (i - 9364)


def moves(i, tag, order):
    """onright / onleft: the first shown button in that direction (a chain of conditions), noop at the end"""
    out, before = '', []
    for j in order:
        cond = ' + '.join(['![%s]' % shown(k) for k in before] + [shown(j)])
        out += '<%s condition="%s">%d</%s>' % (tag, cond, j, tag)
        before.append(j)
    if not order:
        out = '<%s>noop</%s>' % (tag, tag)
    return out


def main():
    s = io.open(P, encoding='utf-8').read()
    o = s
    for n, i in enumerate(IDS):
        m = re.search(r'(<control type="button" id="%d">)((?:(?!</control>).)*?)(</control>)' % i, s)
        if not m:
            raise SystemExit('kbnav: button %d not found' % i)
        body = re.sub(r'<on(?:left|right)[^>]*>[^<]*</on(?:left|right)>', '', m.group(2))
        nav = moves(i, 'onright', IDS[n + 1:]) + moves(i, 'onleft', list(reversed(IDS[:n])))
        s = s[:m.start()] + m.group(1) + body + nav + m.group(3) + s[m.end():]
    if s != o:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('kbnav: Includes_FGSWin.xml')


if __name__ == '__main__':
    main()
