# -*- coding: utf-8 -*-
"""0.56.56 the mood engine's leftovers, after _src/nomood2_05656.py: the morning / afternoon / evening colour tokens
(m_*, a_*, e_* in every colors/*.xml), the mood pictures (dialogs/panel_{m,a,e,n}.png and their _sq twins except the
one in use, aeon/glow_art*_{m,a,e}.png, aeon/icons/sunset.png) and the mood strings (31461 "Kept all day", 31733-31737
Auto / Morning / Afternoon / Evening / Night, 32150 "now") in every language. Refuses if anything still uses them.
Repeatable."""
import glob
import io
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
COLOUR = re.compile(r'[ \t]*<color name="[mae]_[a-z0-9]+">[^<]*</color>\r?\n')
MEDIA = ['dialogs/panel_m.png', 'dialogs/panel_a.png', 'dialogs/panel_e.png', 'dialogs/panel_n.png',
         'dialogs/panel_m_sq.png', 'dialogs/panel_a_sq.png', 'dialogs/panel_e_sq.png',
         'aeon/glow_art_m.png', 'aeon/glow_art_a.png', 'aeon/glow_art_e.png',
         'aeon/glow_art2_m.png', 'aeon/glow_art2_a.png', 'aeon/glow_art2_e.png', 'aeon/icons/sunset.png']
STRINGS = ['31461', '31733', '31734', '31735', '31736', '31737', '32150']


def sources():
    out = ''
    for f in glob.glob(os.path.join(HERE, '1080i', '*.xml')):
        out += io.open(f, encoding='utf-8').read()
    for f in glob.glob(os.path.join(HERE, '..', 'script.aeon.helper', '**', '*.py'), recursive=True):
        out += io.open(f, encoding='utf-8', errors='ignore').read()
    return out


def main():
    src = sources()
    if re.search(r'(?<![A-Za-z0-9_])[mae]_(surface|ink|panel|accent|ground|raised)(?![A-Za-z0-9_])', src):
        raise SystemExit('nomood3: a mood colour is still used')
    for m in MEDIA:
        if m in src:
            raise SystemExit('nomood3: %s still used' % m)
    for sid in STRINGS:
        if re.search(r'(LOCALIZE\[|skin\.aeon\.fuse |getLocalizedString\()%s[\]\)]' % sid, src):
            raise SystemExit('nomood3: string %s still used' % sid)
    n = 0
    for f in glob.glob(os.path.join(HERE, 'colors', '*.xml')):
        s = io.open(f, encoding='utf-8', newline='').read()
        t = COLOUR.sub('', s)
        if t != s:
            io.open(f, 'w', encoding='utf-8', newline='').write(t)
            n += 1
    print('nomood3: colour files', n)
    gone = 0
    for m in MEDIA:
        p = os.path.join(HERE, 'media', *m.split('/'))
        if os.path.exists(p):
            os.remove(p)
            gone += 1
    print('nomood3: pictures removed', gone)
    k = 0
    for f in glob.glob(os.path.join(HERE, 'language', '*', 'strings.po')):
        s = io.open(f, encoding='utf-8', newline='').read()
        t = s
        for sid in STRINGS:
            t = re.sub(r'msgctxt "#%s"\r?\nmsgid "[^\n]*"\r?\nmsgstr "[^\n]*"\r?\n(\r?\n)?' % sid, '', t)
        if t != s:
            io.open(f, 'w', encoding='utf-8', newline='').write(t)
            k += 1
    print('nomood3: language files', k)


if __name__ == '__main__':
    main()
