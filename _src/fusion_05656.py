# -*- coding: utf-8 -*-
"""0.56.56 the fourth Skin style (aeon.fgmenu = system), "Fused Glass" until now, is called Fusion (user, 2026-11-20:
"Fused Glass - Fused Glass (maybe rename it to Fusion to avoid the weird double name?)" and "Fusion will be what we have
been building the last few days with a combination of rounded and hard edges"). The theme keeps "Fused Glass" (32402).
New string 32821 "Fusion" (a name: the same in every language) on the style row, its preview card and the setup
wizard's style step; the style's descriptions (32574, 32691, 32694) name it Fusion in all 23 languages. Repeatable."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.join(HERE, '..')
D = os.path.join(SKIN, '1080i')
NEW = 32821
OLD = '$ADDON[skin.aeon.fuse 32402]'
FUS = '$ADDON[skin.aeon.fuse %d]' % NEW


def rw(path, fn):
    s = io.open(path, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(path, 'w', encoding='utf-8', newline='\n').write(t)
        print('fusion:', os.path.relpath(path, SKIN))


def skinsettings(s):
    lines = s.split('\n')
    for i, line in enumerate(lines):
        if OLD not in line:
            continue
        # the style row 9748 and the style preview card (labels shown by aeon.fgmenu); the theme row 9744 keeps its name
        if 'pickrow),9748' in line or ('Control.HasFocus(9748)' in line and 'Skin.String(aeon.fgmenu),system' in line):
            lines[i] = line.replace(OLD, FUS)
    return '\n'.join(lines)


def wizard(s):
    # the style step: the item whose icon is the fgstyle_system shot (and the second list's matching item)
    s = re.sub(r'<label>\$ADDON\[skin\.aeon\.fuse 32402\]</label>(\s*<label2>[^<]*</label2>\s*<icon>[^<]*fgstyle_system[^<]*</icon>)',
               lambda m: '<label>' + FUS + '</label>' + m.group(1), s)
    return re.sub(r'<label>\$ADDON\[skin\.aeon\.fuse 32402\]</label>(\s*(?:<label2>[^<]*</label2>\s*)?'
                  r'<onclick>SetProperty\(aeon\.wiz\.fgmenu,system,home\))', lambda m: '<label>' + FUS + '</label>' + m.group(1), s)


def po(s, en):
    if 'msgctxt "#%d"' % NEW not in s:
        block = '\nmsgctxt "#%d"\nmsgid "Fusion"\nmsgstr "%s"\n' % (NEW, '' if en else 'Fusion')
        s = s.rstrip('\n') + '\n' + block
    def entry(sid, fix):
        nonlocal s
        m = re.search(r'(msgctxt "#%d"\nmsgid ")([^\n]*)("\nmsgstr ")([^\n]*)(")' % sid, s)
        if not m:
            return
        mid, mstr = fix(m.group(2), True), fix(m.group(4), False)
        s = s[:m.start()] + m.group(1) + mid + m.group(3) + mstr + m.group(5) + s[m.end():]
    # 32574: "... Frost: ... Fused Glass: the System screen's menus ..." -> the first Fused Glass is the style
    entry(32574, lambda t, i: t.replace('Fused Glass', 'Fusion', 1).replace('Fused-Glass', 'Fusion', 1))
    # 32691: "Menus and dialogs in the Fused Glass style" -> Fusion
    entry(32691, lambda t, i: t.replace('in the Fused Glass style', 'in Fusion').replace('Fused Glass', 'Fusion') if i
          else t.replace('Fused Glass', 'Fusion').replace('Fused-Glass', 'Fusion'))
    # 32694: "... in Dark, Clear, Frost or the Fused Glass style." -> the last Fused Glass is the style
    def last(t, i):
        if i:
            return t.replace('or the Fused Glass style', 'or Fusion')
        k = t.rfind('Fused Glass')
        return t if k < 0 else t[:k] + 'Fusion' + t[k + len('Fused Glass'):]
    entry(32694, last)
    return s


def main():
    rw(os.path.join(D, 'SkinSettings.xml'), skinsettings)
    rw(os.path.join(D, 'Custom_1173_SetupWizard.xml'), wizard)
    ld = os.path.join(SKIN, 'language')
    for lang in sorted(os.listdir(ld)):
        p = os.path.join(ld, lang, 'strings.po')
        if os.path.exists(p):
            rw(p, lambda s, en=lang.endswith('en_gb'): po(s, en))


if __name__ == '__main__':
    main()
