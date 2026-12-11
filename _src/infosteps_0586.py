"""0.58.6 infosteps: the video information page in Aeon, Aeon Glass and Fused Glass (Dark style), VidInfo_PageClassic.

Reference canvas notes (user, 2026-12-11, board 9 "Extra screens", rows Down x1 / Down x2):
  "cards need to be fully visible on page, now they are cut off at the bottom"
  "... we don't need to see the partial bottom of the last screen on top there"
  "add progress bar, ending at"
What changes:
  * every Down step shows whole sections only: the section above the focused one at the top (y 108, under the up
    chevron) and the focused one under it; sections outside the view fade out (no leftovers at the top, nothing
    cut at the foot). Slides: first step -556 (was -440), the rest -32 more than before.
  * the foot: a lower, shorter fade and the next section's name with the chevron on one line (y 1022), so the
    hero + story cards fit above it, also with the two-line chips.
  * the Ending at card: a progress bar for a film / episode with a resume point (TV shows already had theirs).
Re-runnable (marker 0.58.6 infosteps)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, '..', '1080i', 'Includes_VideoInfo.xml')
t = open(F, encoding='utf-8').read()
t0 = t
MARK = '<!-- 0.58.6 infosteps -->'

a = t.index('<include name="VidInfo_PageClassic">')
b = t.index('<include>VidInfo_FullPlot</include>', a)
page = t[a:b]

if MARK not in page:
    # 1. slides
    h = page.index('<include>VidInfo_Hero</include>')
    head, rest = page[:h], page[h:]
    n = head.count('end="0,-440"')
    head = head.replace('end="0,-440"', 'end="0,-556"')
    for old in (2120, 1700, 1280, 860):
        n += head.count('end="0,-%d"' % old)
        head = head.replace('end="0,-%d"' % old, 'end="0,-%d"' % (old + 32))
    print('slides changed:', n)

    # 2. sections fade out when they are not on the screen
    ANY = ('[Control.HasFocus(9309) | Control.HasFocus(50) | Control.HasFocus(9301) | Control.HasFocus(9302) | '
           'Control.HasFocus(9303)]')

    def wrap(inner, hide):
        return ('<control type="group">%s<animation effect="fade" start="100" end="0" time="200" condition="%s" '
                'reversible="true">Conditional</animation>%s</control>' % (MARK, hide, inner))

    oc = t.index('<include name="VidInfo_OnlineRows">')
    online = t[oc:t.index('</include>\n\t<include name="VidInfo_CastItem">', oc)]
    r9301 = online[online.index('<include content="VidInfo_OnlineRow"><param name="id" value="9301"/>'):]
    r9301 = r9301[:r9301.index('</include>') + len('</include>')]
    r9302 = online[online.index('<include content="VidInfo_OnlineRow"><param name="id" value="9302"/>'):]
    r9302 = r9302[:r9302.index('</include>') + len('</include>')]
    reps = [
        ('<include>VidInfo_Hero</include>', ANY),
        ('<include>VidInfo_LowerCards</include>',
         '%s + ![Control.HasFocus(9309) | [Control.HasFocus(50) + !$EXP[VidInfo_HasMedia]]]' % ANY),
        ('<include>VidInfo_MoreRow</include>',
         '%s + ![Control.HasFocus(9309) | [Control.HasFocus(50) + !$EXP[VidInfo_HasMedia]]]' % ANY),
        ('<include>VidInfo_MediaRow</include>', '![Control.HasFocus(9309) | Control.HasFocus(50)]'),
        ('<include>VidInfo_CastRow</include>', '![Control.HasFocus(50) | Control.HasFocus(9301)]'),
    ]
    for inc, hide in reps:
        assert rest.count(inc) == 1, inc
        rest = rest.replace(inc, wrap(inc, hide))
    assert rest.count('<include>VidInfo_OnlineRows</include>') == 1
    rest = rest.replace('<include>VidInfo_OnlineRows</include>',
                        wrap(r9301, '![Control.HasFocus(9301) | Control.HasFocus(9302)]') +
                        wrap(r9302, '![Control.HasFocus(9302) | Control.HasFocus(9303)]') +
                        wrap('<include>VidInfo_ReviewRow</include>', '!Control.HasFocus(9303)'))

    # 3. the foot: lower fade, name + chevron on one line; a shorter fade at the top
    OLDFOOT = ('<control type="image"><left>0</left><top>900</top><width>1920</width><height>180</height><texture colordiffuse="$VAR[VidInfo_C_Fade]">common/aeon_fade_up.png</texture></control>'
               '<control type="label"><left>0</left><top>984</top><width>1920</width><height>30</height><align>center</align><aligny>center</aligny><font>st_cap_16</font><textcolor>bfffffff</textcolor><label>[UPPERCASE]$VAR[VidInfo_C_Next][/UPPERCASE]</label></control>'
               '<control type="image"><left>940</left><top>1016</top><width>40</width><height>40</height><aspectratio>keep</aspectratio><texture colordiffuse="bfffffff">aeon/icons/chevron_down.png</texture><animation effect="slide" start="0,0" end="0,8" time="900" tween="sine" easing="inout" loop="true" reversible="false" condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation></control>')
    NEWFOOT = (MARK + '<control type="image"><left>0</left><top>1000</top><width>1920</width><height>80</height><texture colordiffuse="$VAR[VidInfo_C_Fade]">common/aeon_fade_up.png</texture></control>'
               '<control type="grouplist"><left>0</left><top>1022</top><width>1920</width><height>40</height><orientation>horizontal</orientation><align>center</align><itemgap>10</itemgap><usecontrolcoords>true</usecontrolcoords>'
               '<control type="label"><width>auto</width><height>40</height><aligny>center</aligny><font>st_cap_16</font><textcolor>bfffffff</textcolor><label>[UPPERCASE]$VAR[VidInfo_C_Next][/UPPERCASE]</label></control>'
               '<control type="image"><top>6</top><width>28</width><height>28</height><aspectratio>keep</aspectratio><texture colordiffuse="bfffffff">aeon/icons/chevron_down.png</texture><animation effect="slide" start="0,0" end="0,5" time="900" tween="sine" easing="inout" loop="true" reversible="false" condition="!Skin.HasSetting(aeon.reducemotion)">Conditional</animation></control></control>')
    after = t[b:]
    assert after.count(OLDFOOT) == 0
    assert rest.count(OLDFOOT) == 1, rest.count(OLDFOOT)
    rest = rest.replace(OLDFOOT, NEWFOOT)
    OLDTOP = '<height>200</height><texture colordiffuse="$VAR[VidInfo_C_Fade]" flipy="true">common/aeon_fade_up.png</texture>'
    assert rest.count(OLDTOP) == 1
    rest = rest.replace(OLDTOP, '<height>100</height><texture colordiffuse="$VAR[VidInfo_C_Fade]" flipy="true">common/aeon_fade_up.png</texture>')
    page = head + rest
    t = t[:a] + page + t[b:]

# 4. the Ending at card: a film's / episode's resume progress
TVBAR = '<info>ListItem.Property(WatchedEpisodePercent)</info>\n\t\t\t\t\t<visible>$EXP[VidView_IsTVType]</visible>\n\t\t\t\t</control>'
if 'infosteps resume bar' not in t:
    assert t.count(TVBAR) == 1, t.count(TVBAR)
    t = t.replace(TVBAR, TVBAR + (
        '<!-- 0.58.6 infosteps resume bar --><control type="progress"><left>36</left><top>162</top><width>532</width><height>8</height>'
        '<texturebg border="4,0,4,0" colordiffuse="$VAR[AG_Line]">aeon/track_8.png</texturebg>'
        '<midtexture subpixel="true" border="4,0,4,0" colordiffuse="$VAR[AG_Accent]">aeon/track_8.png</midtexture>'
        '<info>ListItem.PercentPlayed</info><visible>!$EXP[VidView_IsTVType] + Integer.IsGreater(ListItem.PercentPlayed,0)</visible></control>'))

if t != t0:
    open(F, 'w', encoding='utf-8', newline='').write(t)
print('changed' if t != t0 else 'unchanged', t.count(MARK), t.count('infosteps resume bar'))
