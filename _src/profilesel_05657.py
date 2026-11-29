# -*- coding: utf-8 -*-
"""0.56.57 Profiles (SettingsProfile.xml): the profile in use is Kodi's selected item, and Kodi draws a selected
item's labels in <selectedcolor> (white by default), not <textcolor>. On the focus bar the name was white on white in
Fused Glass / Fusion and white on light grey in Aeon. Every label in the profile list now gets a selectedcolor equal
to its textcolor; the label without a textcolor (unfocused list, focused layout) gets AG_Ink for both. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'SettingsProfile.xml')


def fix(m):
    lab = m.group(0)
    if '<selectedcolor>' in lab:
        return lab
    tc = re.search(r'<textcolor>([^<]+)</textcolor>', lab)
    if tc:
        return lab.replace(tc.group(0), tc.group(0) + '<selectedcolor>%s</selectedcolor>' % tc.group(1), 1)
    return lab.replace('<label>', '<textcolor>$VAR[AG_Ink]</textcolor><selectedcolor>$VAR[AG_Ink]</selectedcolor><label>', 1)


def main():
    s = io.open(P, encoding='utf-8').read()
    i = s.index('<control type="list" id="2">')
    j = s.index('</focusedlayout>', i)
    b = re.sub(r'<control type="label">.*?</control>', fix, s[i:j], flags=re.S)
    if b.count('<selectedcolor>') != 6:
        raise SystemExit('profilesel: %d labels' % b.count('<selectedcolor>'))
    t = s[:i] + b + s[j:]
    if t != s:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
        print('profilesel: SettingsProfile.xml')


if __name__ == '__main__':
    main()
