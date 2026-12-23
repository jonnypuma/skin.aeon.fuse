# -*- coding: utf-8 -*-
"""0.59.0 inkfix: text that vanished on its own focus bar (user, 2026-12-22: "Fix the faults"; found with ink_audit.py).

1. Kodi draws a SELECTED item (the channel or track that plays, a ticked row) in <selectedcolor>, by default the light
   ink: white on the white bar. Every label with on-bar ink now names the same ink for both (rows are often built from
   shared includes, so the whole file is searched; outside a list Kodi does not use the second colour).
2. Fused Glass's play queue (Music_SongLayout) drew the focused row in the light ink, white on white for every track:
   the row is drawn twice, light without the focus, on-bar ink with it.
3. The plain list row (Includes_Views) kept dark ink when Focus highlight is Frost or Outline, where the bar is not
   white: AG_RowFocusInk turns white there.
4. The library's song row (MusicView_SongRow) takes its inks as params: new param sel, the playing song's ink.
5. Aeon's guide search: the gold date and TIMER chip on the white bar turn dark (Srch_Mark).
6. The same for black text on a gold tag ("Default" in the versions window is only shown on a ticked item, so it was always
   white on gold) and the red "Error" of the timer rules.
Run after any generator that writes focused rows, then _src/ink_audit.py. Repeatable."""
import glob
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
ONBAR = re.compile(r'OnBar|onbar|OnAccent|onaccent|FocusInk|EpgOnInk|FG_SearchInk|Srch_|WizInk|0f1115|0b0d11|0b0b0b|101215|ff000000|ffe05a4f')


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wr(p, s):
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def label(m):
    s = m.group(0)
    c = re.search(r'<textcolor\b[^>]*>([^<]*)</textcolor>', s)
    if not c or '<selectedcolor' in s or not ONBAR.search(c.group(1)):
        return s
    label.n += 1
    return s[:c.end()] + '<selectedcolor>%s</selectedcolor>' % c.group(1) + s[c.end():]


# 5. guide search (before 1, which gives the new ink its selected colour)
p = os.path.join(D, 'Includes_FGSWin.xml')
s = rd(p)
if 'name="Srch_Mark"' not in s:
    a = s.index('<include name="FGS_Search">')
    f0 = s.index('<focusedlayout', a)
    f1 = s.index('</focusedlayout>', f0)
    foc = s[f0:f1]
    assert foc.count('<textcolor>fg_mark</textcolor>') == 2 and foc.count('colordiffuse="ffe8b04b"') == 1
    foc = foc.replace('<textcolor>fg_mark</textcolor>', '<textcolor>$VAR[Srch_Mark]</textcolor>').replace('colordiffuse="ffe8b04b"', 'colordiffuse="$VAR[Srch_Mark]"')
    s = s[:f0] + foc + s[f1:]
    i = s.index('<variable name="Srch_Ink">')
    s = s[:i] + '<variable name="Srch_Mark"><value condition="!Skin.HasSetting(aeon.vglass) + !$EXP[FGS] + Control.HasFocus(50)">d9101215</value><value>ffe8b04b</value></variable>\n' + s[i:]
    wr(p, s)
    print('Includes_FGSWin: guide search')

# 4. the library's song row
p = os.path.join(D, 'Includes_Views_Music.xml')
s = rd(p)
if '$PARAM[sel]' not in s:
    a = s.index('<include name="MusicView_SongRow">')
    b = s.index('</include>', s.index('</definition>', a))
    blk = s[a:b]
    for k in ('ink', 'ink2'):
        blk = blk.replace('<textcolor>$PARAM[%s]</textcolor>' % k, '<textcolor>$PARAM[%s]</textcolor><selectedcolor>$PARAM[sel]</selectedcolor>' % k)
    blk = blk.replace('<definition>', '<param name="sel">$VAR[AG_Ink]</param>\n\t\t<definition>', 1)
    s = s[:a] + blk + s[b:]
    old = '<param name="ink2" value="$VAR[MusicView_FocusInk2]"/>'
    assert s.count(old) == 1
    wr(p, s.replace(old, old + '<param name="sel" value="$VAR[MusicView_FocusInk]"/>'))
    print('Includes_Views_Music: song row')

# 1. the playing / ticked item
for p in sorted(glob.glob(os.path.join(D, '*.xml'))):
    s = rd(p)
    label.n = 0
    new = re.sub(r'<control type="(?:label|textbox)"(?:(?!<control\b).)*?</control>', label, s, flags=re.S)
    if label.n:
        wr(p, new)
        print('%-34s %d labels' % (os.path.basename(p), label.n))

# 2. the song row
p = os.path.join(D, 'Includes_Music.xml')
s = rd(p)
nl = '\r\n' if '\r\n' in s else '\n'
MARK = '<!-- 0.59.0 inkfix: on-bar ink with the focus -->'
if MARK not in s:
    s = s.replace('\r\n', '\n')
    a = s.index('<include name="Music_SongLayout">')
    f0 = s.index('<focusedlayout', a)
    r0 = s.index('\t\t\t\t<include content="Music_SongRow">', f0)
    r1 = s.index('</include>\n', r0) + len('</include>\n')
    row = s[r0:r1]
    inner = ''.join('\t' + x + '\n' for x in row.rstrip('\n').split('\n'))
    light = inner
    dark = inner.replace('value="$VAR[AG_Ink]"', 'value="$VAR[Aeon_OnBarInk]"')
    assert dark != inner
    dark = dark.replace('</include>\n', ''.join('\t<param name="%s" value="$VAR[%s]"/>\n\t\t\t\t\t' % kv for kv in
                        (('ink3', 'Aeon_OnBarInk3'), ('mark', 'Aeon_OnBarInk'), ('sel', 'Aeon_OnBarInk'), ('sel3', 'Aeon_OnBarInk3'))) + '</include>\n')
    s = s[:r0] + ('\t\t\t\t%s\n\t\t\t\t<control type="group">\n\t\t\t\t\t<visible>!Control.HasFocus($PARAM[list_id])</visible>\n%s\t\t\t\t</control>\n'
                  '\t\t\t\t<control type="group">\n\t\t\t\t\t<visible>Control.HasFocus($PARAM[list_id])</visible>\n%s\t\t\t\t</control>\n'
                  % (MARK, light, dark)) + s[r1:]
    a = s.index('<include name="Music_SongRow">')
    b = s.index('\n\t</include>', a)
    blk = s[a:b]
    blk = blk.replace('\t\t<definition>', '\t\t<param name="ink3">$VAR[AG_Ink3]</param>\n\t\t<param name="mark">$VAR[AG_Accent]</param>\n'
                      '\t\t<param name="sel">$VAR[AG_Ink]</param>\n\t\t<param name="sel3">$VAR[AG_Ink]</param>\n\t\t<definition>', 1)
    for col, new, sel in (('$VAR[AG_Ink3]', '$PARAM[ink3]', 'sel3'), ('$VAR[AG_Accent]', '$PARAM[mark]', 'sel'), ('$PARAM[title_color]', '$PARAM[title_color]', 'sel')):
        old = '<textcolor>%s</textcolor>' % col
        assert old in blk, col
        blk = blk.replace(old, '<textcolor>%s</textcolor><selectedcolor>$PARAM[%s]</selectedcolor>' % (new, sel))
    s = s[:a] + blk + s[b:]
    wr(p, s.replace('\n', nl))
    print('Includes_Music: song row')

# 3. the plain list row
p = os.path.join(D, 'Includes_Views.xml')
s = rd(p)
if '$VAR[AG_RowFocusInk]' not in s:
    n = s.count('$VAR[AG_FocusInk]')
    wr(p, s.replace('$VAR[AG_FocusInk]', '$VAR[AG_RowFocusInk]'))
    print('Includes_Views: %d inks' % n)
p = os.path.join(D, 'Includes_Aeon_Glass.xml')
s = rd(p)
if 'name="AG_RowFocusInk"' not in s:
    i = s.index('\t<variable name="AG_FocusInk_L">')
    wr(p, s[:i] + '\t<!-- 0.59.0 inkfix: rows whose bar follows Focus highlight --><variable name="AG_RowFocusInk"><value condition="$EXP[Aeon_FGlass] + $EXP[FG_FocusLight]">ffffffff</value>'
       '<value>$VAR[AG_FocusInk]</value></variable>\n' + s[i:])
    print('Includes_Aeon_Glass: AG_RowFocusInk')
