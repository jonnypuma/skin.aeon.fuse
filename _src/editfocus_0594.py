"""0.59.4: three text fields get the focus bar of every other row (the user, 2026-12-30: "Yes, fix it").

They had no texturefocus of their own and fell back on Defaults.xml's edit field: a square, nearly white bar in every style. In
Aeon Glass the focus is frosted, never white; in Fused Glass it is rounded. With the row's include (Aeon_TexRowFocus) and its
ink they follow the style and its focus bar setting; Aeon looks as before.

- the search field of the guide search      (GuideSearch_Classic, 9)
- the value of a smart playlist rule        (SPRule_Classic, 17)
- the name of a new media source            (MS_Classic, 12)

Fusion has its own pages for all three. Safe to run again. A scan of every focusable control (2026-12-30) found no others.
"""
import os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i'))
FIELDS = (('Includes_FGSWin.xml', 'GuideSearch_Classic', 9), ('Includes_FGSWin.xml', 'SPRule_Classic', 17), ('Includes_Fused.xml', 'MS_Classic', 12))
MARK = '<include>Aeon_TexRowFocus</include>'
for f, name, cid in FIELDS:
    t = open(f, encoding='utf-8', newline='').read()
    i = t.index('<include name="%s">' % name)
    m = re.compile(r'<control type="edit" id="%d">(\s*)' % cid).search(t, i)
    assert m and '<include name="' not in t[i + 5:m.start()], (f, name)
    if t.startswith('<focusedcolor>', m.end()):
        continue
    t = t[:m.end()] + '<focusedcolor>$VAR[Aeon_OnBarInk]</focusedcolor>' + m.group(1) + MARK + m.group(1) + t[m.end():]
    open(f, 'w', encoding='utf-8', newline='').write(t)
    print(name, cid, 'row focus')
