# -*- coding: utf-8 -*-
"""0.59.1: a context menu with more rows than fit says so (the user: "nothing shows that there are more rows below the
last visible one"). Kodi tells it for the menu's button list: Container(996).HasNext / HasPrevious.
  - Aeon's menu styles (Mosaic, Ledger, Bridge, Tab slab; functions ctx_* of ms_menus.py): an arrow box in the corner of
    the first / last row on screen (Ledger: in its spine, whose row numbers are hidden while the list scrolls), and the
    count "2 / 23" works up to 40 rows (it stopped at 20, and a film's menu with add-ons has more).
  - Aeon Glass, Fused Glass (Ctx_Classic) and Fusion (FGS_Ctx): an arrow above / below the list.
Only the context menu's part of Includes_MenuStyles.xml is written: later scripts changed other parts. Repeatable."""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
X = os.path.join(HERE, '..', '1080i')
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import ms_menus as M  # noqa: E402

MARK = '<!-- 0.59.1 ctxmore -->'


def rd(n):
    return io.open(os.path.join(X, n), encoding='utf-8').read()


def wr(n, s, old):
    if s != old:
        io.open(os.path.join(X, n), 'w', encoding='utf-8', newline='\n').write(s)
        print('ctxmore:', n)


def button990(s):
    m = re.search(r'<control type="button" id="990">.*?</control>', s, re.S)
    return m.group(0)


def styles():
    n = 'Includes_MenuStyles.xml'
    old = s = rd(n)
    # expressions and variables: one block, where the first of them stands
    pat = re.compile(r'[ \t]*<(expression|variable) name="MS_Ctx[^"]*">.*?</\1>\n', re.S)
    at = pat.search(s).start()
    s = pat.sub('', s)
    head = [h for h in M.HEAD if re.search(r'<(?:expression|variable) name="MS_Ctx', h)]
    s = s[:at] + ''.join(h.rstrip('\n') + '\n' for h in head) + s[at:]
    for st in M.STYLES:
        name = '<include name="MS_Ctx_%s">' % st
        i = s.index(name)
        j = s.index('<include name="', i + 10)
        cur = s[i:j]
        new = M.include('MS_Ctx_' + st, M.BODY['Ctx'][st]())
        new = new[new.index(name):]
        new = new.replace(button990(new), button990(cur), 1)     # with the press movement of a later script
        k = cur.rindex('</include>')
        s = s[:i] + new.rstrip()[:-len('</include>')] + s[i + k:]
    wr(n, s, old)


def arrow(x, y, up, cond='Container(996)'):
    return ('<control type="image"><left>%d</left><top>%d</top><width>32</width><height>32</height><aspectratio>keep</aspectratio>'
            '<texture colordiffuse="ccffffff">aeon/icons/chevron_%s.png</texture><visible>%s.%s</visible></control>'
            % (x, y, 'up' if up else 'down', cond, 'HasPrevious' if up else 'HasNext'))


def after_list(s, name, x, up, down):
    i = s.index('<include name="%s">' % name)
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    b = re.sub(r'\n[ \t]*' + re.escape(MARK) + r'[^\n]*', '', b)
    g = b.index('id="996"')
    depth, k = 1, b.index('>', g) + 1
    for m in re.compile(r'<control\b|</control>').finditer(b, k):
        depth += 1 if m.group(0) != '</control>' else -1
        if not depth:
            k = m.end()
            break
    b = b[:k] + '\n\t\t\t\t' + MARK + arrow(x, up, True) + arrow(x, down, False) + b[k:]
    return s[:i] + b + s[j:]


def main():
    styles()
    old = rd('Includes_Dialogs.xml')
    wr('Includes_Dialogs.xml', after_list(old, 'Ctx_Classic', 264, -42, 846), old)
    old = rd('Includes_Fused.xml')
    wr('Includes_Fused.xml', after_list(old, 'FGS_Ctx', 1169, 139, 961), old)


if __name__ == '__main__':
    main()
