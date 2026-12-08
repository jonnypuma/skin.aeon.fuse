"""0.57.1 mskbrecent: recent searches under the Aeon menu-style keyboards (Mosaic, Ledger, Bridge, Tab slab) when the
keyboard is open on the Search page (1150). One strip flush under the keyboard: a heading cell and up to ten tiles
(helper Window(Home).Property(aeon.search.1..10)), four in view, scrolling sideways. OK on a tile =
RunScript(script.aeon.helper,kbsearch,N): the helper types that search and presses Done. Down from the keyboard's
bottom row reaches the strip, Up goes back to Space.
Run after ms_menus.py / make_keyboard.py / mskbsearch_05658.py. Repeatable (the old strip is taken out first)."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_MenuStyles.xml')
LID = 9690
SHOW = 'Window.IsVisible(1150) + Integer.IsGreater(Window(Home).Property(aeon.search.count),0)'
VIS = 'Control.IsVisible(%d)' % LID
H = 71   # key height; the strip is one key row (72 with the 1 px seam)

# per style: strip x, y (inside the keyboard group), heading width, tile width, tile count in view, bottom-row ids
STYLES = {
    'mosaic': dict(x=0, y=504, head=287, tile=328, ids=('304', '303', '302', '32', '305', '306', '8', '310')),
    'ledger': dict(x=0, y=576, head=96, tile=400, icon=True, ids=('304', '303', '302', '32', '305', '306', '8', '310')),
    'bridge': dict(x=0, y=576, head=287, tile=328, ids=('304', '303', '302', '32', '305', '306', '8', '307')),
    'tabslab': dict(x=0, y=600, head=319, tile=244, ids=('32', '305', '306', '8')),
}


def items():
    out = []
    for n in range(1, 11):
        p = 'Window(Home).Property(aeon.search.%d)' % n
        out.append('<item><label>$INFO[%s]</label><onclick>RunScript(script.aeon.helper,kbsearch,%d)</onclick>'
                   '<visible>!String.IsEmpty(%s)</visible></item>' % (p, n, p))
    return ''.join(out)


def strip(st, c):
    x, y, hw, tw = c['x'], c['y'], c['head'], c['tile']
    lw = tw * 4
    g = ['<control type="group"><!-- mskbrecent --><left>%d</left><top>%d</top><visible>%s</visible>' % (x, y, SHOW)]
    # the heading cell: Ledger keeps its icon column, the others a caption like the keyboard's own keys
    if c.get('icon'):
        g.append('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
                 '<texture colordiffuse="$VAR[Aeon_BoxAccent]">common/white.png</texture></control>' % (hw, H + 1))
        g.append('<control type="image"><left>%d</left><top>%d</top><width>36</width><height>36</height>'
                 '<aspectratio>keep</aspectratio><texture colordiffuse="f0ffffff">aeon/icons/search.png</texture></control>'
                 % ((hw - 36) // 2, (H + 1 - 36) // 2))
    else:
        g.append('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
                 '<texture colordiffuse="$VAR[Aeon_BoxAccent]">common/white.png</texture></control>' % (hw, H + 1))
        g.append('<control type="label"><left>24</left><top>0</top><width>%d</width><height>%d</height><align>center</align>'
                 '<aligny>center</aligny><font>cap_20</font><textcolor>ffffffff</textcolor>'
                 '<label>[UPPERCASE]$ADDON[skin.aeon.fuse 32406][/UPPERCASE]</label></control>' % (hw - 48, H + 1))
    g.append('<control type="image"><left>%d</left><top>0</top><width>%d</width><height>%d</height>'
             '<texture colordiffuse="x_deep">common/white.png</texture></control>' % (hw, lw, H + 1))
    lay = ('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
           '<texture colordiffuse="%%s">common/white.png</texture></control>'
           '<control type="label"><left>24</left><top>0</top><width>%d</width><height>%d</height><align>center</align>'
           '<aligny>center</aligny><font>ui_24_semibold</font><textcolor>%%s</textcolor><label>$INFO[ListItem.Label]</label>'
           '%%s</control>' % (tw - 1, H, tw - 48, H))
    g.append('<control type="list" id="%d"><left>%d</left><top>0</top><width>%d</width><height>%d</height>'
             '<orientation>horizontal</orientation><scrolltime tween="quadratic">200</scrolltime>'
             '<onup>32</onup><ondown>noop</ondown><onleft>noop</onleft><onright>noop</onright>'
             '<itemlayout width="%d" height="%d">%s</itemlayout>'
             '<focusedlayout width="%d" height="%d"><control type="group"><visible>!Control.HasFocus(%d)</visible>%s</control>'
             '<control type="group"><visible>Control.HasFocus(%d)</visible>%s</control></focusedlayout>'
             '<content>%s</content></control>'
             % (LID, hw, lw, H, tw, H, lay % ('x_raised', 'e6ffffff', ''), tw, H, LID, lay % ('x_raised', 'e6ffffff', ''),
                LID, lay % ('aeon_white', 'aeon_onbar', '<scroll>true</scroll>'), items()))
    g.append('</control>')
    return ''.join(g)


def downs(body):
    """bottom-row button: Down goes to the strip when it shows, else where it went before"""
    if '>%d</ondown>' % LID in body:
        return body
    def cond(m):
        c = m.group(1)
        return '<ondown condition="%s + !%s">' % (c, VIS)
    body = re.sub(r'<ondown condition="([^"]*)">', cond, body)
    body = body.replace('<ondown>', '<ondown condition="!%s">' % VIS)
    i = body.index('<ondown')
    return body[:i] + '<ondown condition="%s">%d</ondown>' % (VIS, LID) + body[i:]


def main():
    s = open(F, encoding='utf-8').read()
    for st, c in STYLES.items():
        a = s.index('<include name="MS_Kb_%s">' % st)
        b = s.index('\n\t</include>', a)
        t = s[a:b]
        # out with an earlier run's strip
        t = re.sub(r'<control type="group"><!-- mskbrecent -->.*?<content>.*?</content></control></control>\n', '', t,
                   flags=re.S)
        # bottom-row buttons
        for cid in c['ids']:
            m = re.search(r'<control type="(?:button|radiobutton)" id="%s">' % cid, t)
            assert m, (st, cid)
            e = t.index('</control>', m.start())
            t = t[:m.start()] + downs(t[m.start():e]) + t[e:]
        # the strip goes in the keyboard's own group (Bridge's slide on the Search page moves it too)
        g = re.search(r'<control type="group"><left>\d+</left><top>\d+</top>(<animation[^\n]*?<!-- mskbsearch -->)?\n', t)
        assert g, st
        t = t[:g.end()] + strip(st, c) + '\n' + t[g.end():]
        s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('ok')


if __name__ == '__main__':
    main()
