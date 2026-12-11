"""0.58.6 info2art: player information page 2 in Aeon, Aeon Glass and Fused Glass (Dark style).

Reference canvas notes (user, 2026-12-11, board 15 "Media facts", row "Player information page 2"):
  "P7 MEL shown twice"  -> the Dynamic range row read FG_ChipHDR ("DV P7 MEL") plus the profile again;
                           now Info2_DynRange: "DOLBY VISION · P7 MEL" (the profile once), other HDR as before.
  "add poster and fanart background like Fusion has" -> Fusion's layers (black, show / film fanart,
                           the two vignettes) behind the card, and the poster on the right of the card when
                           there is no season list (films). Aeon looks: square poster; Fused Glass: r-masked.
Re-runnable: every insert is marked and skipped when present."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, '..', '1080i', 'Includes_FusedPlayer.xml')
t = open(F, encoding='utf-8').read()
n0 = t

DV = ('[String.IsEqual(VideoPlayer.HdrType,dolbyvision) | String.IsEqual(VideoPlayer.HdrType,dv) | '
      'String.IsEqual(VideoPlayer.HdrType,dovi)]')
VAR = ('<variable name="Info2_DynRange"><!-- 0.58.6 info2art -->'
       '<value condition="%s">$LOCALIZE[31419]$INFO[Window(Home).Property(aeon.pf.dvp),  ·  ,]</value>'
       '<value>$VAR[OSD_FlagHDR]</value></variable>' % DV)

OLD = '$VAR[FG_ChipHDR]$INFO[Window(Home).Property(aeon.pf.dvp),  ·  ,]'
print('dynamic range rows:', t.count(OLD))
t = t.replace(OLD, '$VAR[Info2_DynRange]')
if 'name="Info2_DynRange"' not in t:
    t = t.replace('<variable name="Info2A_Band">', VAR + '\n\t<variable name="Info2A_Band">', 1)

BG = ('<!-- 0.58.6 info2art bg --><control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height>'
      '<texture colordiffuse="ff000000">common/white.png</texture></control>'
      '<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><aspectratio>scale</aspectratio>'
      '<texture background="true">$VAR[FGS_FSFanart]</texture></control>'
      '<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><texture>fg/fgs_vi_l.png</texture></control>'
      '<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><texture>fg/fgs_vi_b.png</texture></control>')


def poster(mask):
    d = ' diffuse="fg/m380x570.png"' if mask else ''
    return ('<!-- 0.58.6 info2art poster --><control type="image"><left>1404</left><top>292</top><width>380</width><height>570</height>'
            '<aspectratio>scale</aspectratio><visible>String.IsEmpty(Window(Home).Property(aeon.pf.seasonpath)) + '
            '!String.IsEmpty(Player.Art(poster))</visible><texture%s background="true">$INFO[Player.Art(poster)]</texture></control>' % d)


def endof(a):
    # the include's end: the next top-level include / variable (inner <include>X</include> calls are not the end)
    c = [x for x in (t.find('<include name=', a + 10), t.find('<variable name=', a + 10)) if x > 0]
    return min(c) if c else t.rindex('</includes>')


ANIM_END = '<effect type="slide" start="0,24" end="0,0" time="260" tween="cubic" easing="out"/></animation>'
SEASON = '<visible>!String.IsEmpty(Window(Home).Property(aeon.pf.seasonpath))</visible>'
for name, mask in (('FullInfo_Page2Aeon', False), ('FG_FullInfoPage2_Classic', True)):
    a = t.index('<include name="%s">' % name)
    b = endof(a)
    body = t[a:b]
    if '0.58.6 info2art bg' not in body:
        i = body.index(ANIM_END) + len(ANIM_END)
        body = body[:i] + '\n\t\t\t' + BG + body[i:]
    if '0.58.6 info2art poster' not in body:
        j = body.index(SEASON)
        j = body.rindex('<control type="group">', 0, j)
        body = body[:j] + poster(mask) + '\n\t\t\t' + body[j:]
    t = t[:a] + body + t[b:]

if t != n0:
    open(F, 'w', encoding='utf-8', newline='').write(t)
print('changed' if t != n0 else 'unchanged')
for name in ('FullInfo_Page2Aeon', 'FG_FullInfoPage2_Classic'):
    a = t.index('<include name="%s">' % name)
    body = t[a:endof(a)]
    print(name, body.count('info2art bg'), body.count('info2art poster'), body.count('Info2_DynRange'))
print('defs', len(re.findall('name="Info2_DynRange"', t)))
