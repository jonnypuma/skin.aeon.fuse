# -*- coding: utf-8 -*-
"""0.56.57 (user: "Wizard focus styles: you can remove them"). Aeon Glass's Pill and Tight focus styles (aeon.agfocus
pill / tight: white bars with dark ink) are gone; they broke the Aeon Glass rule (frosted focus, white text). Left:
Default (the frosted rectangle), Frost and Outline.
- Skin settings row 9515: a three-segment picker (Default, Frost, Outline), re-indexed, narrower;
- its preview card: the pill / tight pictures out;
- setup wizard step 16 (list 9116): the two items and their pictures out; Wiz_Cur_16 / Wiz_Pos_16 re-numbered;
- Includes_Aeon_Glass.xml: AG_FocusDark (pill / tight's dark ink, first value of 11 colour variables), the tight value
  of AG_FocusTex (its fallback is now frost), AG_BtnFocusTex_pill_sq / _tight_sq out;
- media: fg/fx_pill_sq, fx_tight_sq, fxb_pill_sq, fxb_tight_sq and the two wizard pictures deleted;
- Startup: a skin still set to pill or tight goes back to Default.
The strings "Pill" / "Tight" stay (Fused Glass's Focus highlight uses them). Repeatable."""
import io
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = os.path.join(HERE, '1080i')
MARK = '<!-- 0.56.57 nopilltight -->'
GONE = ('agfocus),pill)', 'agfocus),tight)')
CTRL = re.compile(r'<control type="(?:image|label|group)">(?:(?!<control).)*?</control>', re.S)


def rd(fn):
    return io.open(os.path.join(D, fn), encoding='utf-8').read()


def wr(fn, s):
    io.open(os.path.join(D, fn), 'w', encoding='utf-8', newline='\n').write(s)
    print('nopilltight:', fn)


def settings(s):
    if MARK in s:
        return s
    a = s.index('<control type="button" id="9515">')
    e = s.index('<!-- row 9759 -->', a)
    b = s[a:e]
    lines = b.split('\n')
    keep = []
    for ln in lines:
        if any(g in ln for g in GONE):
            continue
        if ('Property(aeon.pick),3)' in ln or 'Property(aeon.pick),4)' in ln) and ('<onleft' in ln or '<onright' in ln):
            continue
        keep.append(ln)
    b = '\n'.join(keep)
    b = b.replace('Property(aeon.pick),2)">SetProperty(aeon.pick,3,home)</onright>', 'Property(aeon.pick),2)">noop</onright>')
    # frost 2 -> 1, outline 3 -> 2 (the entry lines, the apply lines and the segment pictures)
    b = b.replace('agfocus),frost)]">SetProperty(aeon.pick,2,home)', 'agfocus),frost)]">SetProperty(aeon.pick,1,home)')
    b = b.replace('agfocus),outline)]">SetProperty(aeon.pick,3,home)', 'agfocus),outline)]">SetProperty(aeon.pick,2,home)')
    b = re.sub(r'Property\(aeon\.pick\),2\)( \+ !\[\[String\.IsEqual\(Skin\.String\(aeon\.agfocus\),frost\))', r'Property(aeon.pick),1)\1', b)
    b = re.sub(r'Property\(aeon\.pick\),3\)( \+ !\[\[String\.IsEqual\(Skin\.String\(aeon\.agfocus\),outline\))', r'Property(aeon.pick),2)\1', b)
    out = []
    for ln in b.split('\n'):
        if '<left>503</left>' in ln and 'agfocus),frost)' in ln:
            ln = ln.replace('<left>503</left>', '<left>413</left>').replace('Property(aeon.pick),2)', 'Property(aeon.pick),1)')
        elif '<left>630</left>' in ln and 'agfocus),outline)' in ln:
            ln = ln.replace('<left>630</left>', '<left>540</left>').replace('Property(aeon.pick),3)', 'Property(aeon.pick),2)')
        out.append(ln)
    b = '\n'.join(out)
    b = b.replace('<left>311</left><top>13</top><width>549</width>', '<left>311</left><top>13</top><width>356</width>')
    b = b.replace('<left>307</left><top>9</top><width>557</width>', '<left>307</left><top>9</top><width>364</width>')
    if 'pill' in b.replace('Pill', '') and 'agfocus),pill' in b:
        raise SystemExit('nopilltight: pill left in row 9515')
    s = s[:a] + MARK + b + s[e:]
    # the preview card: drop the pictures shown for pill / tight
    def drop(m):
        return '' if any(g in m.group(0) for g in GONE) else m.group(0)
    s = CTRL.sub(drop, s)
    return s


def agstep(w):
    """the wizard's Aeon Glass focus step number (16 in 0.56.57; 17 since the 0.56.59 Gold focus accent step)"""
    i = w.index('Skin.SetString(aeon.agfocus,')
    return int(re.findall(r'<control type="list" id="91(\d\d)">', w[:i])[-1])


def wizard(s):
    if MARK in s:
        return s
    a = s.index('<control type="list" id="91%02d">' % agstep(s))
    e = s.index('</control>', s.index('</content>', a))
    b = s[a:e]
    b = re.sub(r'\s*<item>(?:(?!</item>).)*?glass_agfocus_(?:pill|tight)\.jpg.*?</item>', '', b, flags=re.S)
    if 'agfocus,pill' in b or 'agfocus,tight' in b:
        raise SystemExit('nopilltight: wizard items')
    return s[:a] + MARK + b + s[e:]


def wizvars(s):
    if MARK in s:
        return s
    n = agstep(io.open(os.path.join(D, 'Custom_1173_SetupWizard.xml'), encoding='utf-8').read())
    old_cur = re.search(r'<variable name="Wiz_Cur_%d">.*?</variable>' % n, s, re.S).group(0)
    new_cur = ('<variable name="Wiz_Cur_%d">' % n + MARK +
               '<value condition="String.IsEqual(Skin.String(aeon.agfocus),frost)">frost</value>'
               '<value condition="String.IsEqual(Skin.String(aeon.agfocus),outline)">outline</value>'
               '<value>default</value></variable>')
    old_pos = re.search(r'<variable name="Wiz_Pos_%d">.*?</variable>' % n, s, re.S).group(0)
    new_pos = ('<variable name="Wiz_Pos_%d">' % n +
               '<value condition="String.IsEqual(Skin.String(aeon.agfocus),frost)">$NUMBER[1]</value>'
               '<value condition="String.IsEqual(Skin.String(aeon.agfocus),outline)">$NUMBER[2]</value>'
               '<value>$NUMBER[0]</value></variable>')
    return s.replace(old_cur, new_cur).replace(old_pos, new_pos)


def glass(s):
    if MARK in s:
        return s
    s, n = re.subn(r'\n\t*<value condition="\$EXP\[AG_FocusDark\]">[^<]*</value>', '', s)
    s, k = re.subn(r'\t*<expression name="AG_FocusDark">[^<]*</expression>\n', '', s)
    if n != 11 or k != 1:
        raise SystemExit('nopilltight: AG_FocusDark %d values, %d expressions' % (n, k))
    s = s.replace('\t\t<value condition="String.IsEqual(Skin.String(aeon.agfocus),tight)">fg/fx_tight_sq.png</value>\n', '')
    s = s.replace('<value>fg/fx_pill_sq.png</value>', '<value>fg/fx_frost_sq.png</value>')
    s = re.sub(r'\t*<include name="AG_BtnFocusTex_(?:pill|tight)_sq">.*?</include>\n', '', s)
    s = re.sub(r'\t*<include condition="[^"]*agfocus\),(?:pill|tight)\)">AG_BtnFocusTex_(?:pill|tight)_sq</include>\n', '', s)
    if 'fx_pill_sq' in s or 'fx_tight_sq' in s or 'fxb_pill' in s or 'fxb_tight' in s:
        raise SystemExit('nopilltight: textures still named')
    return s.replace('<expression name="AG_FocusOn">', MARK + '<expression name="AG_FocusOn">', 1)


def startup(s):
    if MARK in s:
        return s
    line = ('<onload condition="String.IsEqual(Skin.String(aeon.agfocus),pill) | String.IsEqual(Skin.String(aeon.agfocus),tight)">'
            'Skin.Reset(aeon.agfocus)</onload>' + MARK)
    k = s.index('<onload')
    return s[:k] + line + '\n\t' + s[k:]


def main():
    for fn, f in (('SkinSettings.xml', settings), ('Custom_1173_SetupWizard.xml', wizard), ('Includes_Aeon_Wizard.xml', wizvars),
                  ('Includes_Aeon_Glass.xml', glass), ('Startup.xml', startup)):
        s = rd(fn)
        t = f(s)
        if t != s:
            wr(fn, t)
    for rel in ('fg/fx_pill_sq.png', 'fg/fx_tight_sq.png', 'fg/fxb_pill_sq.png', 'fg/fxb_tight_sq.png',
                'aeon/wizard/shots/glass_agfocus_pill.jpg', 'aeon/wizard/shots/glass_agfocus_tight.jpg'):
        p = os.path.join(HERE, 'media', *rel.split('/'))
        if os.path.exists(p):
            os.remove(p)
            print('nopilltight: deleted', rel)


if __name__ == '__main__':
    main()
