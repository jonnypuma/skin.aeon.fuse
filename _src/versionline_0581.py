# -*- coding: utf-8 -*-
"""0.58.1 Version picker on the poster (panel 5101, Fused + Aeon themes): each version says its resolution and source,
and chevrons show that Up / Down move through the versions (user 2026-12-09).

Two versions of a film are often both called "Standard Edition" (9: a 2160p WEB-DL and a 1080p BluRay Remux), so
the picker could not tell them apart. Under the version name the row now shows e.g. "4K  ·  WEB-DL" /
"1080p  ·  BluRay Remux": the resolution is Kodi's own (ListItem.VideoResolution of the version item), the source is
read from the file name (String.Contains ignores case). Only in version mode ($EXP[Aeon_C_Version]); the picker also
lists the films of a set. Chevrons above and below the poster show while there is a version (or set film) that way.
Idempotent: everything it adds carries the marker below and is taken out before it is put in again."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.path.join(os.path.dirname(HERE), '1080i')
MARK = '<!-- verline_0581 -->'
VARS_FILE = 'Includes_Aeon_Video.xml'

F = 'ListItem.FileName'


def has(*words):
    return ' | '.join('String.Contains(%s,%s)' % (F, w) for w in words)


# first match wins: remux before bluray / dvd, rips before the plain disc names
SOURCES = (
    ('[%s] + [%s]' % (has('remux'), has('bluray', 'blu-ray', 'bdremux', 'uhd')), 'BluRay Remux'),
    ('[%s] + [%s]' % (has('remux'), has('dvd')), 'DVD Remux'),
    (has('remux'), 'Remux'),
    (has('web-dl', 'webdl', 'web.dl', 'web dl'), 'WEB-DL'),
    (has('webrip', 'web-rip', 'web.rip'), 'WEBRip'),
    (has('bdrip'), 'BDRip'),
    (has('brrip'), 'BRRip'),
    (has('bluray', 'blu-ray', 'bdmv'), 'BluRay'),
    (has('hdtv'), 'HDTV'),
    (has('dvdrip'), 'DVDRip'),
    (has('hdrip'), 'HDRip'),
    (has('.web.', '-web.', '.web-'), 'WEB'),
    (has('dvd'), 'DVD'),
)


def variables():
    src = ['\t<variable name="Aeon_VerSrc">' + MARK]
    for cond, name in SOURCES:
        src.append('\t\t<value condition="%s">%s</value>' % (cond, name))
    src.append('\t</variable>')
    any_src = ' | '.join('[%s]' % c for c, _ in SOURCES)
    res = ['\t<variable name="Aeon_VerRes">' + MARK,
           '\t\t<value condition="String.IsEqual(ListItem.VideoResolution,4K) | String.IsEqual(ListItem.VideoResolution,8K)">'
           '$INFO[ListItem.VideoResolution]</value>',
           '\t\t<value>$INFO[ListItem.VideoResolution,,p]</value>',
           '\t</variable>']
    line = ['\t<expression name="Aeon_VerHasSrc">%s%s</expression>' % (any_src, MARK),
            '\t<variable name="Aeon_VerLine">' + MARK,
            '\t\t<value condition="!String.IsEmpty(ListItem.VideoResolution) + $EXP[Aeon_VerHasSrc]">'
            '$VAR[Aeon_VerRes]  ·  $VAR[Aeon_VerSrc]</value>',
            '\t\t<value condition="!String.IsEmpty(ListItem.VideoResolution)">$VAR[Aeon_VerRes]</value>',
            '\t\t<value>$VAR[Aeon_VerSrc]</value>',
            '\t</variable>']
    return src + res + line


def chevron(left, top, up, bob):
    cond = ('Integer.IsGreater(Container(5101).CurrentItem,1)' if up
            else 'Integer.IsLess(Container(5101).CurrentItem,Container(5101).NumItems)')
    return ('<control type="image">%s<left>%d</left><top>%d</top><width>40</width><height>40</height>'
            '<aspectratio>keep</aspectratio><texture colordiffuse="bfffffff">aeon/icons/chevron_%s.png</texture>'
            '<animation effect="slide" start="0,0" end="0,%d" time="900" tween="sine" easing="inout" loop="true" '
            'reversible="false" condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation>'
            '<visible>%s</visible></control>' % (MARK, left, top, 'up' if up else 'down', -bob if up else bob, cond))


def line(left, top, width, height):
    return ('<control type="label">%s<left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>center</align>'
            '<aligny>center</aligny><font>lb_small_20_bold</font><textcolor>e6ffffff</textcolor>'
            '<selectedcolor>e6ffffff</selectedcolor><label>$VAR[Aeon_VerLine]</label>'
            '<visible>$EXP[Aeon_C_Version]</visible></control>' % (MARK, left, top, width, height))


# theme: (file, version label start, line, chevrons, controls to move down {old top: new top})
THEMES = {
    'Includes_Fused.xml': (line(30, 452, 527, 30), chevron(273, 236, True, 8), chevron(273, 660, False, 8),
                           {'470': '500', '496': '526', '580': '610'}),
    'Includes_Aeon_Video.xml': (line(20, 606, 687, 36), chevron(343, 266, True, 8), chevron(343, 948, False, 8), {}),
}
CTRL = re.compile(r'<control type="(?:image|label)">%s.*?</control>' % re.escape(MARK), re.S)
MOVED = re.compile(r'<top>(\d+)</top><!-- verline_0581 moved from (\d+) -->')


def main():
    for fname, (label, up, down, moves) in THEMES.items():
        path = os.path.join(XML, fname)
        with io.open(path, encoding='utf-8', newline='') as f:
            text = f.read()
        nl = '\r\n' if '\r\n' in text else '\n'
        new = text
        # take out what an earlier run put in
        new = re.sub(r'[ \t]*<(variable|expression) name="Aeon_Ver\w+">%s.*?</\1>\r?\n' % re.escape(MARK), '', new, flags=re.S)
        new = re.sub(r'[ \t]*<expression name="Aeon_VerHasSrc">.*?%s</expression>\r?\n' % re.escape(MARK), '', new)
        new = CTRL.sub('', new)
        new = MOVED.sub(lambda m: '<top>%s</top>' % m.group(2), new)
        # the picker's focused row
        i = new.index('<control type="panel" id="5101">')
        a = new.index('<focusedlayout', i)
        b = new.index('</focusedlayout>', a)
        lay = new[a:b]
        k = lay.index('$INFO[ListItem.VideoVersionName]')
        k = lay.index('</control>', k) + len('</control>')
        lay = lay[:k] + label + lay[k:]
        if moves:
            def move(m):
                top = m.group(1)
                if top in moves:
                    return '<top>%s</top><!-- verline_0581 moved from %s -->' % (moves[top], top)
                return m.group(0)
            # only the play ring, play icon and meta line (the controls after the new label)
            head, tail = lay[:k + len(label)], lay[k + len(label):]
            tail = re.sub(r'<top>(\d+)</top>', move, tail)
            lay = head + tail
        lay = lay + up + down
        new = new[:a] + lay + new[b:]
        if fname == VARS_FILE:
            j = new.index('<includes>') + len('<includes>')
            j = new.index('\n', j) + 1
            new = new[:j] + nl.join(variables()) + nl + new[j:]
        if new != text:
            with io.open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(new)
            print('wrote', fname)


if __name__ == '__main__':
    main()
