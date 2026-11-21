# -*- coding: utf-8 -*-
"""0.56.56 the Fuse menu theme (aeon.menutheme = fused: rounded cards in Aeon and Aeon Glass) is removed (user,
2026-11-20, design language: Aeon and Aeon Glass hard edges everywhere; asked "Remove it"). In Skin settings > Skin
style the Fuse pill stays visible but dimmed (never hidden, see feedback "show options dimmed") and the helper refuses
the value (swap.py menutheme, wizard.plan) and moves anyone on Fuse back to the standard menus at start (helper 0.3.126).
The two row descriptions lose their Fuse sentence in all languages. Repeatable."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.join(HERE, '..')
DIM = '40ffffff'


def skinsettings():
    p = os.path.join(SKIN, '1080i', 'SkinSettings.xml')
    s = io.open(p, encoding='utf-8').read()
    t = re.sub(r'<textcolor>[^<]*</textcolor>(<label>Fuse</label>)', '<textcolor>%s</textcolor>\\1' % DIM, s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('nofuse: SkinSettings.xml')


def cut(text):
    """drop the sentence that names Fuse and everything after it"""
    k = text.find('Fuse')
    if k < 0:
        return text
    head = text[:k]
    m = max(head.rfind('. '), head.rfind('。'), head.rfind('．'))
    if m < 0:
        return text
    return head[:m + 1].rstrip()


def po():
    ld = os.path.join(SKIN, 'language')
    for lang in sorted(os.listdir(ld)):
        p = os.path.join(ld, lang, 'strings.po')
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        o = s
        for sid in (32456, 32457):
            m = re.search(r'(msgctxt "#%d"\nmsgid ")([^\n]*)("\nmsgstr ")([^\n]*)(")' % sid, s)
            if m:
                s = s[:m.start()] + m.group(1) + cut(m.group(2)) + m.group(3) + cut(m.group(4)) + m.group(5) + s[m.end():]
        if s != o:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
            print('nofuse:', lang)


if __name__ == '__main__':
    skinsettings()
    po()
