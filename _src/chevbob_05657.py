# -*- coding: utf-8 -*-
"""0.56.57 (user: "can we animate the chevrons we use elsewhere too, e.g. for sets and multiversion movies?"). The
chevrons that point the way in the library views now move like the information page's (a 900 ms sine bob, looped,
off with Reduce motion), smaller to suit their size:
- the up / down pills on the versions / set panes (lists 5101 in the Aeon film view, 5221 and 5241 in the Aeon views):
  the up chevron bobs up, the down one down (4 px);
- the chevron on a focused row that has versions or is a set (pointing right: Right enters them) bobs right (4 px).
Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = 'chevbob'


def bob(dx, dy):
    return ('<animation effect="slide" start="0,0" end="%d,%d" time="900" tween="sine" easing="inout" loop="true" '
            'reversible="false" condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation><!-- 0.56.57 %s -->'
            % (dx, dy, MARK))


PILL_GROUP = re.compile(r'(<control type="group">\s*<visible>Control\.HasFocus\((\d+)\) \+ Integer\.IsGreater\(Container\(\2\)\.'
                        r'(CurrentItem,1|NumItems,Container\(\2\)\.CurrentItem)\)</visible>)(.*?)(</control>\s*</control>)', re.S)


def pills(s):
    n = 0

    def sub(m):
        nonlocal n
        body = m.group(4)
        if MARK in body or 'chevron_down.png' not in body:
            return m.group(0)
        dy = -4 if m.group(3) == 'CurrentItem,1' else 4
        k = body.rindex('chevron_down.png</texture>') + len('chevron_down.png</texture>')
        n += 1
        return m.group(1) + body[:k] + bob(0, dy) + body[k:] + m.group(5)
    return PILL_GROUP.sub(sub, s), n


def row(s):
    old = ('<texture colordiffuse="$VAR[Aeon_Accent_L]">aeon/icons/chevron_down.png</texture>'
           '<animation effect="rotate" start="-90" end="-90" center="auto" time="0" condition="true">Conditional</animation>')
    if old not in s or MARK in s[s.index(old):s.index(old) + len(old) + 300]:
        return s, 0
    # the slide goes before the rotate: Kodi applies a control's animations in order, so the bob moves along x
    return s.replace(old, old.replace('<animation effect="rotate"', bob(4, 0) + '<animation effect="rotate"', 1), 1), 1


def main():
    for fn in ('Includes_Aeon_Video.xml', 'Includes_Aeon_Views2.xml'):
        p = os.path.join(D, fn)
        s = io.open(p, encoding='utf-8').read()
        t, a = pills(s)
        t, b = row(t)
        if t != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('chevbob: %s pills %d, row %d' % (fn, a, b))


if __name__ == '__main__':
    main()
