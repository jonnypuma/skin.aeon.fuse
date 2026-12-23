# -*- coding: utf-8 -*-
"""0.59.0 textfix: cut-off text and doubled clocks (user, 2026-12-22: "Fix the faults").

Aeon / Aeon Glass library
 1. poster wall: the version name stood in the title AND at the end of the facts line, where it was cut ("50TH
    ANNIVERSAR"): not repeated when the title has it (expression Aeon_VerTitled = the condition of $VAR[Aeon_Ver]);
    the line is as wide as the panel, so the status after "3:29 LEFT" is whole too.
 2. the media line ("DD 5.1 . 1.78:1 . ... 40 SUBTITLES . 2") was a 1500 px label cut by its shorter row: it is as
    wide as its row now and scrolls when it does not fit.
 3. TV shows: "TRUEHD ATMOS .  . DV . 4K" was made up: a show has no file, and Kodi finds an empty path in every
    aeon.tail list. endchips_0580.py now asks for a file first. A ratio known only to the helper is
    written too ($VAR[EP_VideoAspect] knows both; it was announced and left empty).
 4. Aeon Glass: the header's second clock goes (the rail's corner box has the time in every one of these views).
Fused Glass / Fusion
 5. walls 520 / 521 / 523 / 525 / 526: with both the subtitles and the chapters chip on, the version name moves up to
    the "Ends" line, so the chips fit (FG_VerUp_<id>).
 6. Fusion's player settings panel: the slider is 40 px shorter, so a long name in capitals keeps clear of the value.
Information page (Aeon, Aeon Glass, Fused Glass)
 7. the clock box is drawn after the page's top fade, which covered the hour once you had gone Down.
Fused Glass / Fusion walls and Low list, TV shows
 10. "2025 . TV-MA . 1 season . Continuin": the show's status moves to the end of the line below ("10 of 10 episodes watched .
    Continuing"); the wide panels keep it at the end of the facts (showstatus_0585.py writes both to the facts: run this after).
 11. TV search results: "TUESDAY, 22 DECEMBE..." stands on two lines (Includes_FGSWin.xml; Aeon, Aeon Glass, Fusion - Fused Glass has its own list).
 12. Music queue, the text under the cover: the year stands on the genre line ("Survival Sickness . ..." was cut).
 13. Fusion queue: artist and album under the cover scroll when they are longer than their place.
Aeon / Aeon Glass facts lines
 8. the progress ring's track and arc were two members of a grouplist, so they stood side by side ("O  '"): one group.
Music queue and playlist editor (Aeon Glass, Fused Glass, Fusion; Aeon's own are in msplaylist_0570.py)
 9. the title is the song's title, not Kodi's "01. Artist - Title" (cut before the title); the bar at the bottom has room for
    the artist (it stopped mid-word) and its text keeps clear of the cover.
Run after the generators of these windows (8: also after ringtrack_05653.py), then endchips_0580.py (it writes the
EP_VideoAspect variables) and realaspect_05810.py. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = '<!-- 0.59.0 textfix -->'


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8', newline='').read()


def wr(n, s):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='').write(s)


def one(s, old, new, n=1):
    assert s.count(old) == n, (s.count(old), old[:120])
    return s.replace(old, new)


def control_at(s, i):
    """(start, end) of the control element whose text holds position i (no nested controls)"""
    return s.rfind('<control ', 0, i), s.index('</control>', i) + len('</control>')


# ------------------------------------------------------------------------------------------ Aeon library views
s = rd('Includes_Aeon_Views2.xml')
if 'Aeon_VerTitled' not in s:
    ver = rd('Includes_Aeon_Sub.xml')
    cond = re.search(r'<variable name="Aeon_Ver">\s*<value condition="([^"]+)">', ver).group(1)
    a = s.index('<include name="Aeon_V_Info">')
    b = s.index('</include>\n', s.index('</definition>', a))
    blk = s[a:b]
    i = blk.index('$VAR[Aeon_VerStat]')
    c0, c1 = control_at(blk, i)
    lab = blk[c0:c1]
    blk = blk[:c0] + lab.replace('</control>', '<visible>!$EXP[Aeon_VerTitled]</visible></control>') + MARK + blk[c1:]
    s = s[:a] + '<expression name="Aeon_VerTitled">%s</expression>%s\n\t' % (cond, MARK) + blk + s[b:]
    # the header clock, and the counter's place back
    i = s.index('<label>$INFO[System.Time(HH:mm)]</label>', s.index('<include name="Aeon_V_Header">'))
    c0, c1 = control_at(s, i)
    s = s[:s.rfind('\n', 0, c0) + 1] + s[s.index('\n', c1) + 1:]
    s = one(s, '<animation effect="slide" end="-150,0" time="0" condition="$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]">Conditional</animation>', MARK)
    print('Includes_Aeon_Views2: version, ratio, clock')


SCROLL = '<scroll>true</scroll><scrollsuffix>  \u2022  </scrollsuffix>'      # the line's own dot, not Kodi's " | "


def media_lines(s):
    """the media line's label: its row's width, scrolling"""
    n = 0
    pos = 0
    s = s.replace('<scroll>true</scroll><label>$VAR[Aeon_TxMedia]', SCROLL + '<label>$VAR[Aeon_TxMedia]')
    while True:
        i = s.find('<label>$VAR[Aeon_TxMedia]', pos)
        if i < 0:
            return s, n
        c0, c1 = control_at(s, i)
        lab = s[c0:c1]
        g = s.rfind('<control type="grouplist">', 0, c0)
        head = s[g:c0]
        w = re.search(r'<width>([^<]+)</width>', head).group(1)
        if 'max="1500"' in lab and '<control ' not in head[10:]:       # the row's only label
            new = lab.replace('max="1500"', 'max="%s"' % w).replace('<label>', SCROLL + '<label>', 1)
            s = s[:c0] + new + s[c1:]
            n += 1
            c1 += len(new) - len(lab)
        pos = c1


# the wall's facts line ends at the clear logo's left edge (1300) though the logo stops above it: the whole panel
i = s.index('<control type="grouplist">', s.index('<include name="Aeon_V_Info">'))
j = s.index('<orientation>', i)
if '<width>1280</width>' in s[i:j]:
    s = s[:i] + s[i:j].replace('<width>1280</width>', '<width>1680</width>') + s[j:]
    print('wall facts line: 1680 wide')

# the ratio the helper knows, in the text line of the row in focus and of the views' focused-item copies (_5101 ...)
s = re.sub(r'(<variable name="Aeon_Tx(?:AspB|Media)(?:_\d+)?">)(.*?)(</variable>)', lambda m: m.group(1) + re.sub(
    r'\$VAR\[Aeon_RA_(LI|\d+)_r\]', lambda k: '$VAR[EP_VideoAspect%s]:1' % ('' if k.group(1) == 'LI' else '_' + k.group(1)), m.group(2))
    + m.group(3), s, flags=re.S)

# the bottom bars: the facts and the media line share their row with the ratings / the status: a width that fits beside
# them, scrolling; where the show's logo stands in the bar (from 1330) the lines end before it
def bar(m):
    t = m.group(2)
    logo = '$VAR[Aeon_BarLogo' in t

    def line(k):
        lab = k.group(0)
        if 'scrollsuffix' in lab:
            return lab
        if 'studios.white' in t:                                  # the List view's bar: the studio's logo from 1600
            return re.sub(r' max="\d+"', ' max="500"', lab, count=1).replace('<label>', SCROLL + '<label>', 1)
        room = int(re.findall(r'<control type="grouplist"><left>\d+</left><top>\d+</top><width>(\d+)</width>', t[:k.start()])[-1]) - 340
        def fit(w, cond=''):
            return re.sub(r' max="\d+"', ' max="%d"' % w, lab, count=1).replace('<label>', SCROLL + '<label>', 1).replace(
                '</control>', cond + '</control>')
        if not logo:
            return fit(room)
        return (fit(780, '<visible>$EXP[Aeon_BarLogoOn]</visible>') + fit(room, '<visible>!$EXP[Aeon_BarLogoOn]</visible>'))
    t = re.sub(r'<control type="label"><width min="10" max="(?:1500|1040)">auto</width>(?:(?!</control>).)*?<label>\$VAR\[Aeon_Tx(?:Facts|Media)(?:(?!</control>).)*?</control>',
               line, t, flags=re.S)
    return m.group(1) + t + m.group(3)


s = re.sub(r'(<include name="Aeon_V_Bar\d*">)(.*?)(\n\t</include>)', bar, s, flags=re.S)
if 'name="Aeon_BarLogoOn"' not in s:
    conds = re.findall(r'<value condition="([^"]+)">', re.search(r'<variable name="Aeon_BarLogo">(.*?)</variable>', rd('Includes_Aeon_Sub.xml'), re.S).group(1))
    i = s.index('<include name="Aeon_V_Bar">')
    s = s[:i] + '<expression name="Aeon_BarLogoOn">!Skin.HasSetting(aeon.nologos) + [%s]</expression>%s\n\t' % (
        ' | '.join('[%s]' % c for c in conds), MARK) + s[i:]
    print('bottom bars: lines fit, logo kept free')

# the facts beside the logo: 1330 less the ratings before them (three take 310 px, four 415), so a film's usual line stands still
old = re.search(r'<control type="label"><width min="10" max="780">auto</width>(?:(?!</control>).)*?<label>\$VAR\[Aeon_TxFactsG\]</label>'
                r'(?:(?!</control>).)*?<visible>\$EXP\[Aeon_BarLogoOn\]</visible></control>', s, re.S)
if old:
    two = [old.group(0).replace('max="780"', 'max="%d"' % w).replace('</control>', '<visible>%s$EXP[Aeon_RH_rt]</visible></control>' % no)
           for w, no in ((800, ''), (900, '!'))]
    s = s[:old.start()] + ''.join(two) + s[old.end():]
    print('bottom bar: 800 / 900 px beside the logo')

s, n = media_lines(s)
wr('Includes_Aeon_Views2.xml', s)
v = rd('Includes_Aeon_Video.xml')
v, m = media_lines(v)
wr('Includes_Aeon_Video.xml', v)
print('media lines: %d + %d' % (n, m))

# ------------------------------------------------------------------------------------------ Fused Glass walls
s = rd('Includes_Aeon_Views3.xml')
a = s.index('<include name="Aeon_V528_ViewAeon">')
b = s.index('<include content="Aeon_V_Chips2">', a)
if '<param name="width">900</param>' in s[b:b + 260]:          # "10 OF 10 EPISODES WATCHE": nothing stands beside this row
    s = s[:b] + s[b:].replace('<param name="width">900</param>', '<param name="width">1100</param>', 1)
    wr('Includes_Aeon_Views3.xml', s)
    print('view 528: facts row 1100 wide')

s = rd('Includes_Fused.xml')
if 'name="FG_VerUp_520"' not in s:
    exprs = []
    for vid in ('520', '521', '523', '525', '526'):
        a = s.index('<include name="FG_V%s_View">' % vid)
        b = s.index('\n\t</include>', a)
        blk = s[a:b]
        i = blk.index('<label>$VAR[FG_Ver_%s]</label>' % vid)
        assert blk.count('<label>$VAR[FG_Ver_%s]</label>' % vid) == 1, vid
        c0, c1 = control_at(blk, i)
        lab = blk[c0:c1]
        up = re.sub(r'<width\b[^>]*>auto</width>', '<width min="10" max="280">auto</width>', lab, count=1)
        up = up.replace('<label>', '<scroll>true</scroll><label>', 1).replace('</control>', '<visible>$EXP[FG_VerUp_%s]</visible></control>' % vid)
        blk = blk[:c0] + lab.replace('</control>', '<visible>!$EXP[FG_VerUp_%s]</visible></control>' % vid) + blk[c1:]
        # after the status of every "Ends" line of the panel
        out, pos, n = '', 0, 0
        for m in re.finditer(r'<label>\$VAR\[FG_L%s_Status\]</label>' % vid, blk):
            e0, e1 = control_at(blk, m.start())
            out += blk[pos:e1] + MARK + up
            pos = e1
            n += 1
        assert n, vid
        blk = out + blk[pos:]
        s = s[:a] + blk + s[b:]
        li = 'Container(%s).ListItem.' % vid
        exprs.append('\t<expression name="FG_VerUp_%s">$EXP[Aeon_Chip_lib] + Skin.HasSetting(aeon.mi.sidecar) + String.IsEqual(Window(Home).Property(aeon.mi.path),%sFileNameAndPath)'
                     ' + Skin.HasSetting(aeon.chip.subs) + !String.IsEmpty(Window(Home).Property(aeon.mi.subs.count)) + Skin.HasSetting(aeon.chip.chapters)'
                     ' + !String.IsEmpty(Window(Home).Property(aeon.mi.chapters))</expression>\n' % (vid, li))
        print('wall %s: %d lines' % (vid, n))
    i = s.index('\t<include name="FG_V520_View">')
    s = s[:i] + '\t' + MARK + '\n' + ''.join(exprs) + s[i:]
    wr('Includes_Fused.xml', s)

# ------------------------------------------------------------------------------------------ Fusion player settings
s = rd('Includes_FGSWin.xml')
a = s.index('<include name="FGS_SettingsPanel">')
old = '<include content="Aeon_SettingTemplates"><param name="width" value="759"/><param name="fgs" value="true"/>'
i = s.index(old, a)
if '<param name="sliderwidth"' not in s[i:i + 400]:
    s = s[:i] + old + '<param name="sliderwidth" value="180"/>' + s[i + len(old):]
    wr('Includes_FGSWin.xml', s)
    print('Fusion slider')
# the shared rows had the 220 px written in: without this the shorter slider above does nothing
s = rd('Includes_Aeon_Menu.xml')
a = s.index('<include name="Aeon_SettingTemplates">')
b = s.index('<definition>', a)
if 'name="sliderwidth"' not in s[a:b]:
    e = s.index('</include>\n\t<include name=', b)
    t = s[b:e]
    assert t.count('<sliderwidth>220</sliderwidth>') == 1
    s = s[:b] + '<param name="sliderwidth">220</param>\n\t\t' + t.replace('<sliderwidth>220</sliderwidth>', '<sliderwidth>$PARAM[sliderwidth]</sliderwidth>') + s[e:]
    wr('Includes_Aeon_Menu.xml', s)
    print('settings rows: slider width is a parameter')

# ------------------------------------------------------------------------------------------ information page
s = rd('Includes_VideoInfo.xml')
a = s.index('<include name="VidInfo_PageClassic">')
b = s.index('<include>VidInfo_FullPlot</include>', a)
if MARK not in s[a:b]:
    blk = one(s[a:b], '\t\t<include>Aeon_ClockBox</include>\n', '')
    s = s[:a] + blk + '<include>Aeon_ClockBox</include>' + MARK + '\n\t\t' + s[b:]
    wr('Includes_VideoInfo.xml', s)
    print('information page: clock over the fade')

# ------------------------------------------------------------------------------------------ progress ring in a row

PAIR = re.compile(r'(<!-- 0\.56\.53 ring track -->)(<control type="image">(?:(?!</control>|<left>).)*?pring/track\.png(?:(?!</control>).)*?</control>)'
                  r'\s*(<control type="image">(?:(?!</control>|<left>).)*?pring/\$INFO(?:(?!</control>).)*?</control>)', re.S)


def ring(m):
    track, arc = m.group(2), m.group(3)
    vis = re.findall(r'<visible>[^<]*</visible>', track)
    assert vis == re.findall(r'<visible>[^<]*</visible>', arc), (vis, arc[-300:])
    w, h = re.search(r'<width>(\d+)</width>', track).group(1), re.search(r'<height>(\d+)</height>', track).group(1)
    for v in vis:
        track, arc = track.replace(v, ''), arc.replace(v, '')
    return '<control type="group"><width>%s</width><height>%s</height>%s%s%s%s</control>' % (w, h, m.group(1), track, arc, ''.join(vis))


for f in sorted(os.listdir(D)):
    if f.endswith('.xml'):
        t = rd(f)
        if 'pring/track.png' not in t or MARK + '<control type="group"><width>30' in t:
            continue
        # a pair already in its own group is left alone
        new, k = re.compile(r'(?<!</height>)' + PAIR.pattern, re.S).subn(ring, t)
        if new != t:
            wr(f, new)
            print('%s: %d rings in one group' % (f, k))

# ------------------------------------------------------------------------------------------ music queue, playlist editor
s = rd('Includes_Music.xml')
if 'textfix_0590' not in s:
    s = one(s, """<value condition="ListItem.IsParentFolder">$LOCALIZE[31245]</value>
		<value>$INFO[ListItem.Label]</value>""", """<value condition="ListItem.IsParentFolder">$LOCALIZE[31245]</value>
		<value condition="[Window.IsActive(musicplaylist) | Window.IsActive(musicplaylisteditor)] + !ListItem.IsFolder + !String.IsEmpty(ListItem.Title)">$INFO[ListItem.Title]</value><!-- textfix_0590 -->
		<value>$INFO[ListItem.Label]</value>""")
    a = s.index('<include name="Music_NowPlayingBar">')
    b = s.index('</include>\n\n', s.index('Player.Progress', a))
    t = s[a:b]
    k = t.index('<control type="label">')
    g = t.index('<control type="progress">')
    text = t[k:g].rstrip('\n\t')
    assert text.count('<left>184</left>') == 2 and text.count('<width>420</width>') == 2, text[:300]
    text = text.replace('<left>184</left>', '<left>84</left>').replace('<width>420</width>', '<width>700</width>')
    t = (t[:k] + '<control type="group">\n\t\t\t\t<left>page_margin</left>\n\t\t\t\t' + text + '\n\t\t\t\t</control>\n\t\t\t\t'
         + one(one(t[g:], '<left>632</left>', '<left>932</left>'), '<width>1014</width>', '<width>714</width>'))
    s = s[:a] + t + s[b:]
    wr('Includes_Music.xml', s)
    print('music: song titles, room for the artist')

s = rd('Includes_Fused.xml')
a = s.index('<include name="FGS_PlaylistEditor">')
b = s.index('<!-- end FGS_PlaylistEditor -->', a)
t = s[a:b].replace('<label>$INFO[ListItem.Label]</label>', '<label>$VAR[Music_ItemLabel]</label>')
if t != s[a:b]:
    wr('Includes_Fused.xml', s[:a] + t + s[b:])
    print('Fusion playlist editor: song titles')

# ------------------------------------------------------------------------------------------ Fused walls: the show's status
s = rd('Includes_Fused.xml')
n = 0
for v in ('520', '521', '523', '525', '526', '527'):
    st = '$VAR[FG_L%s_ShowSt]' % v
    m = re.search(r'<variable name="FG_L%s_Meta1">.*?</variable>' % v, s, re.S)
    if st in m.group(0):
        s = s[:m.start()] + m.group(0).replace(st, '') + s[m.end():]
        n += 1
    m = re.search(r'<variable name="FG_L%s_Status">.*?</variable>' % v, s, re.S)
    if st not in m.group(0):
        c = 'String.IsEqual(Container(%s).ListItem.DBType,%%s)' % v
        k = re.search(r'<value condition="%s">([^<]*)</value>' % re.escape(c % 'tvshow' + ' | ' + c % 'season'), m.group(0))
        i = m.start() + k.start()
        s = s[:i] + '<value condition="%s">%s%s</value>' % (c % 'tvshow', k.group(1), st) + '\n\t\t' + s[i:]
        n += 1
if n:
    wr('Includes_Fused.xml', s)
    print('Fused walls: show status on the watched line', n)

# ------------------------------------------------------------------------------------------ TV search: the date on two lines
# a label inside a list never wraps (Kodi makes it a CGUIListLabel); a textbox does, and it centres its lines
s = rd('Includes_FGSWin.xml')
lab = '<label>[UPPERCASE]$INFO[ListItem.StartDate][/UPPERCASE]</label></control>'
s2 = s.replace('<wrapmultiline>true</wrapmultiline>' + lab, lab)
s2 = re.sub(r'<control type="label">(<left>24</left><top>0</top><width>170</width><height>84</height>(?:(?!</control>).)*?' + re.escape(lab) + ')',
            r'<control type="textbox">\1', s2)
assert s2.count(lab) == 2 and len(re.findall(r'<control type="textbox"><left>24</left><top>0</top><width>170</width>', s2)) == 2
if s2 != s:
    wr('Includes_FGSWin.xml', s2)
    print('TV search: date on two lines')

# ------------------------------------------------------------------------------------------ music lists: the year under the cover
s = rd('Includes_Music.xml')
a = '<label>$INFO[ListItem.Artist]$INFO[ListItem.Album,  \u00b7  ,]$INFO[ListItem.Year,  \u00b7  ,]</label>'
if a in s:
    i = s.index(a)
    j = s.index('<label>$INFO[ListItem.Genre]</label>', i)
    assert j - i < 700, 'the genre line is not the next one'
    s = s[:j] + '<label>$VAR[Music_GenreYear]</label>' + s[j + len('<label>$INFO[ListItem.Genre]</label>'):]
    s = s[:i] + a.replace('$INFO[ListItem.Year,  \u00b7  ,]', '') + s[i + len(a):]
    v = s.index('<variable name="Music_ItemLabel">')
    s = s[:v] + """<variable name="Music_GenreYear"><!-- 0.59.0 textfix_0590.py: under the cover -->
		<value condition="!String.IsEmpty(ListItem.Genre)">$INFO[ListItem.Genre]$INFO[ListItem.Year,  \u00b7  ,]</value>
		<value>$INFO[ListItem.Year]</value>
	</variable>
	""" + s[v:]
    wr('Includes_Music.xml', s)
    print('music lists: year on the genre line')

# ------------------------------------------------------------------------------------------ Fusion queue: artist and album under the cover
s = rd('Includes_FGSWin.xml')
a = '<label>$INFO[MusicPlayer.Artist]$INFO[MusicPlayer.Album,  \u00b7  ,]$INFO[VideoPlayer.TVShowTitle]</label>'
n = s.count(a)
assert n, 'Fusion queue label'
if '<scroll>true</scroll>' + a not in s:
    s = s.replace(a, '<scroll>true</scroll>' + a)
    wr('Includes_FGSWin.xml', s)
    print('Fusion queue: artist and album scroll', n)
