# -*- coding: utf-8 -*-
"""0.58.1 Versions manager (DialogVideoManager): the buttons can be reached again (user 2026-12-09).

All four page styles put each button of the row (grouplist 101) inside its own group. A Kodi 22 grouplist does not
link buttons nested in child groups, so Left / Right on Play went nowhere and Down from the versions list (50) did not
reach the row. This gives every nested button explicit Left / Right to its neighbours in the row, puts the group's
visibility on the button too (a button in a hidden group still counts as visible and would take the focus), and
finishes Down from the list (Kodi puts the focus back on it, see below). Disabled buttons (Remove, Set as default with one
version) pass the move on by their own Left / Right. Idempotent."""
import io
import os
import re

from endchips_0580 import span

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.path.join(os.path.dirname(HERE), '1080i')
PAGES = (('Includes_FGSWin.xml', 'VidMgr_PageFGS'), ('Includes_VidMgr.xml', 'VidMgr_PageFG'),
         ('Includes_VidMgr.xml', 'VidMgr_PageAeon'), ('Includes_VidMgr.xml', 'VidMgr_PageAG'))
FLAG = 'String.IsEqual(Window(Home).Property(aeon.vm.down),1)'
DOWN = ('<ondown>SetProperty(aeon.vm.down,1,home)</ondown><ondown>101</ondown>'
        '<onfocus condition="%s">SetFocus(101)</onfocus>'
        '<onfocus condition="%s">ClearProperty(aeon.vm.down,home)</onfocus>' % (FLAG, FLAG))
CHILD = re.compile(r'<control type="group">(?P<pre>(?:(?!<control type="button").)*?)<control type="button" id="(?P<id>\d+)">', re.S)


def fix_row(row):
    kids = list(CHILD.finditer(row))
    ids = [m.group('id') for m in kids]
    out, last = [], 0
    for n, m in enumerate(kids):
        vis = re.search(r'<visible>([^<]*)</visible>', m.group('pre'))
        bstart = m.end()
        bend = row.index('</control>', bstart)
        body = row[bstart:bend]
        if '<onleft>' not in body:
            left = ids[n - 1] if n else 'noop'
            right = ids[n + 1] if n + 1 < len(ids) else 'noop'
            nav = '<onleft>%s</onleft><onright>%s</onright>' % (left, right)
            if vis and vis.group(1).strip() != 'true' and '<visible>' not in body:
                nav += '<visible>%s</visible>' % vis.group(1)
            body = body.replace('<ondown>noop</ondown>', '<ondown>noop</ondown>' + nav, 1)
            assert nav in body, m.group('id')
        out.append(row[last:bstart] + body)
        last = bend
    out.append(row[last:])
    return ''.join(out), ids


def main():
    for fname in sorted(set(f for f, _ in PAGES)):
        path = os.path.join(XML, fname)
        with io.open(path, encoding='utf-8', newline='') as f:
            text = f.read()
        new = text
        for f2, name in PAGES:
            if f2 != fname:
                continue
            s = new.index('<include name="%s">' % name)
            a, b = span(new[s:], '<control type="grouplist" id="101">')
            row, ids = fix_row(new[s + a:s + b])
            new = new[:s + a] + row + new[s + b:]
            # Down from the versions list: Kodi moves the focus, then its UpdateButtons() puts it back on list 50
            # (CGUIDialogVideoManager::OnAction, Kodi 22). The list's onfocus finishes the move on a flag Down sets.
            i = new.index('<control type="list" id="50">', s)
            j = new.index('<scrolltime', i)
            head = re.sub(r'<ondown>.*?</ondown>(<ondown>.*?</ondown>)?(<onfocus condition="[^"]*">[^<]*</onfocus>)*',
                          DOWN, new[i:j], count=1)
            new = new[:i] + head + new[j:]
            print(name, 'row', ids)
        if new != text:
            with io.open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(new)
            print('wrote', fname)


if __name__ == '__main__':
    main()
