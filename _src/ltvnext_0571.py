"""0.57.1 ltvnext (user, 2026-12-05, box shots of channel 2): Fused Glass Live TV.
OSD: the Next programme title (x 1092, 700 wide) ran under the playing title and its red LIVE pill. It now starts
right of the title row (x 1400, 392 wide).
Info (DialogFullScreenInfo, Live TV page): the playing title and the Next title were both cut. The title now has the
whole width of the text column (1432; scrolls when even that is too short) and Next is its own line under the plot
("NEXT · 18:00  title", full width); the panel grows 40 px upward to make room.
Run after fg_osd / fg_fullinfo / fg_cjk_names. Repeatable."""
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')


def rw(name, fn):
    p = os.path.join(D, name)
    s = open(p, encoding='utf-8').read()
    n = fn(s)
    if n != s:
        open(p, 'w', encoding='utf-8', newline='').write(n)
    return n != s


def osd(s):
    a = s.index('<visible>$EXP[FG_OSDLive] + !String.IsEmpty(VideoPlayer.NextTitle)</visible>')
    b = s.index('</control>\n\t\t</control>', a)
    t = s[a:b]
    t = t.replace('<left>1092</left><top>784</top><width>700</width>', '<left>1400</left><top>784</top><width>392</width>')
    t = t.replace('<left>1092</left><top>808</top><width>700</width>', '<left>1400</left><top>808</top><width>392</width>')
    return s[:a] + t + s[b:]


def info(s):
    a = s.index('<visible>String.IsEmpty(Window(fullscreeninfo).Property(fgpage)) + $EXP[FG_OSDLive]</visible>')
    b = s.index('<!-- second page: file and season', a)
    t = s[a:b]
    if 'ltvnext' in t:
        return s
    up = [  # (old, new): the panel and everything above the progress bar 40 px up
        ('<left>56</left><top>636</top><width>1808</width><height>446</height>', '<left>56</left><top>596</top><width>1808</width><height>486</height>'),
        ('<left>96</left><top>676</top><width>1728</width><height>366</height>', '<left>96</left><top>636</top><width>1728</width><height>406</height>'),
        ('<left>136</left><top>712</top><width>176</width><height>200</height>', '<left>136</left><top>672</top><width>176</width><height>200</height>'),
        ('<left>152</left><top>728</top>', '<left>152</left><top>688</top>'),
        ('<left>136</left><top>852</top>', '<left>136</left><top>812</top>'),
        ('<left>352</left><top>712</top><width>1000</width>', '<left>352</left><top>672</top><width>1432</width>'),
        ('<left>352</left><top>740</top><width>1000</width>', '<left>352</left><top>700</top><width>1432</width>'),
        ('<width max="890">auto</width><height>64</height><aligny>center</aligny><font>pl_display_48</font><textcolor>ffffffff</textcolor><label>$INFO[VideoPlayer.Title]</label>',
         '<width max="1338">auto</width><height>64</height><aligny>center</aligny><font>pl_display_48</font><textcolor>ffffffff</textcolor><label>$INFO[VideoPlayer.Title]</label><scroll>true</scroll>'),
        ('<left>352</left><top>810</top><width>1000</width><height>66</height>', '<left>352</left><top>770</top><width>1432</width><height>66</height>'),
    ]
    for o, n in up:
        k = t.count(o)
        assert k >= 1, o
        t = t.replace(o, n)
    m = re.search(r'<control type="group"><left>1420</left><top>712</top><visible>!String.IsEmpty\(VideoPlayer.NextTitle\)</visible>.*?</control></control>', t)
    assert m
    nxt = ('<control type="grouplist"><!-- ltvnext --><left>352</left><top>846</top><width>1432</width><height>34</height>'
           '<orientation>horizontal</orientation><itemgap>16</itemgap><usecontrolcoords>true</usecontrolcoords>'
           '<visible>!String.IsEmpty(VideoPlayer.NextTitle)</visible>'
           '<control type="label"><width max="300">auto</width><height>34</height><aligny>center</aligny><font>pl_cap_16</font>'
           '<textcolor>99ffffff</textcolor><label>[UPPERCASE]$LOCALIZE[19031]$INFO[VideoPlayer.NextStartTime,  ·  ,][/UPPERCASE]</label></control>'
           '<control type="label"><width max="1110">auto</width><height>34</height><aligny>center</aligny><font>un_pl_ui_22_bold</font>'
           '<textcolor>ffffffff</textcolor><label>$INFO[VideoPlayer.NextTitle]</label><scroll>true</scroll></control></control>')
    t = t[:m.start()] + nxt + t[m.end():]
    return s[:a] + t + s[b:]


print('osd', rw('Includes_FusedPlayer.xml', osd))
print('info', rw('Includes_FusedPlayer.xml', info))
