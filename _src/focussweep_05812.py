"""0.58.12: one focus colour rule for every look (user 2026-12-17, "Yes, apply it" to the audit in
skin.glass/mockups/focus-audit/focus_audit.md).

Rule
- Fused Glass + Fusion: every frame round a picture or card that shows focus is gold (fg_mark), always.
- Fusion bars: Edge + Frost (fgs_bar_fr) tinted $VAR[FGS_FocusTint] (white, or gold with Gold focus accent), white ink.
- Aeon + Aeon Glass: frames in the look's accent ($VAR[Aeon_FrameAccent]: palette accent in Aeon, AG_Accent in Aeon
  Glass).

Not changed on purpose: markers (current item, tab underlines, radio dots, the Live TV "now" chip, the show filter chip
in Search), disabled chips (their texturefocus is their normal look), play icon rings, the Home menu row (Aeon Glass nav
pills), Spotlight (look independent) and the Aeon button templates (primary buttons).

Repeatable and scoped by include name. Run LAST (after realaspect_05810.py and osdgold_05812.py).
"""
import io
import os
import re

SKIN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
D = os.path.join(SKIN, '1080i')
GOLD = 'fg_mark'
ACC = '$VAR[Aeon_FrameAccent]'
VAR_ACC = ('<variable name="Aeon_FrameAccent"><value condition="$EXP[Aeon_VGlass]">$VAR[AG_Accent]</value>'
           '<value>aeon_accent</value></variable><!-- 0.58.12 focussweep -->\n\t')


def tex(col, path, border=None):
    b = ' border="%s"' % border if border else ''
    return '<texture%s colordiffuse="%s">%s</texture>' % (b, col, path)


# (file, include or None for the whole file, old string, new string, how many, optional text that must follow)
R = []


def frame(f, inc, path, border, old, new, n, vis=None, tag='texture'):
    b = ' border="%s"' % border if border else ''
    R.append((f, inc, '<%s%s colordiffuse="%s">%s</%s>' % (tag, b, old, path, tag),
              '<%s%s colordiffuse="%s">%s</%s>' % (tag, b, new, path, tag), n, vis))


FGS = 'Includes_FGSWin.xml'
FU = 'Includes_Fused.xml'
# ---- Fusion frames
frame('Includes_MusicInfo.xml', 'MusInfo_PageFGS', 'fg/ring16.png', 19, 'ffffffff', GOLD, 4)
frame('Includes_MusicInfo.xml', 'MusInfo_PageFGS', 'aeon/ring_cast.png', None, 'ffffffff', GOLD, 2)
frame(FGS, 'FGS_Recordings', 'fg/ring14.png', 17, 'ffffffff', GOLD, 1)
frame(FGS, 'PVRGrpMgr_PageFGS', 'fg/ring16.png', 19, 'ffffffff', GOLD, 2)
frame(FGS, 'ColPick_PageFGS', 'fg/ring16.png', 19, 'ffffffff', GOLD, 1)
frame(FGS, 'FontPick_PageFGS', 'fg/ring20.png', 23, 'ffffffff', GOLD, 1)
frame(FGS, 'VidMgr_PageFGS', 'fg/e20.png', 20, 'ccffffff', GOLD, 1, '<visible>Control.HasFocus(50)</visible>')
frame(FGS, 'FGS_SettingsPanel', 'fg/ring12.png', 15, 'ffffffff', GOLD, 2)
frame('Includes_Aeon_Showcase.xml', 'PSC_Views', 'fg/ring16.png', 19, '$VAR[FGS_FocusTint]', GOLD, 2)
frame('Includes_Aeon_Showcase.xml', 'PSC_Views', 'fg/ring16.png', 19, '$VAR[FGS_FocusTint]', GOLD, 1, tag='bordertexture')
# ---- Fusion season list (player information, File and season page): white bar -> Edge + Frost, white ink
SEASON_BAR = ('<texture border="16" colordiffuse="ffffffff">fg/r16.png</texture><visible>Control.HasFocus(9502)</visible>',
              '<texture border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texture>'
              '<visible>Control.HasFocus(9502)</visible>')
# ---- both Fused looks
frame('Includes_Settings.xml', 'Dlg_SettingsPanel', 'fg/ring12.png', 15, 'ffffffff', GOLD, 2)
frame('Custom_1180_Person.xml', None, 'aeon/ring_circle.png', None, 'ffffffff', GOLD, 2, 'Skin.HasSetting(aeon.fglass)</visible>')
frame('Includes_Aeon_Home.xml', 'Aeon_H_StripTile', 'fg/ring16.png', 19, 'ffffffff', GOLD, 3)
for inc, n in (('Aeon_V_Tile', 5), ('Aeon_V523_ViewAeon', 1), ('Aeon_V531_ViewAeon', 1)):
    frame('Includes_Aeon_Views2.xml', inc, 'fg/ri16.png', 16, 'ffffffff', GOLD, n)
frame('Includes_Aeon_Views2.xml', 'Aeon_V_BannerRow', 'fg/ring16.png', 19, 'ffffffff', GOLD, 1)
for inc, n in (('Aeon_V528_ViewAeon', 2), ('Aeon_V529_Tile', 1), ('Aeon_V529_EpTile', 1), ('Aeon_V529_ViewAeon', 1)):
    frame('Includes_Aeon_Views3.xml', inc, 'fg/ri16.png', 16, 'ffffffff', GOLD, n)
frame('Includes_Aeon_Video.xml', 'Aeon_LogoTile', 'fg/ri16.png', 16, 'ffffffff', GOLD, 1)
frame(FU, 'Aeon_H_Pictures', 'fg/ri16.png', 16, 'ffffffff', GOLD, 1)
frame(FU, 'Aeon_H_Favourites_Classic', 'fg/ri16.png', 16, 'ffffffff', GOLD, 1)
frame('Includes_Planner.xml', 'Planner_WeekClassic', 'fg/ri16.png', 16, 'ffffffff', GOLD, 7)
frame('Includes_MusicInfo.xml', 'MusInfo_ArtistRows', 'fg/ring16.png', 19, 'ffffffff', GOLD, 2)
frame(FGS, 'Login_PageClassic', 'fg/ring20.png', 23, 'ffffffff', GOLD, 1)
frame(FU, 'FG_SearchWindow', 'fg/ring16.png', 19, 'ffffffff', GOLD, 1)
frame('Includes_FusedPlayer.xml', 'FG_Bookmarks', 'fg/ring16.png', 19, 'ffffffff', GOLD, 1)
frame('Includes_FusedPlayer.xml', 'OSD_Bookmarks_Classic', 'fg/ring16.png', 19, 'ffffffff', GOLD, 1)
frame('Includes_VideoInfo.xml', 'VidInfo_PageFGS', 'fg/ring20.png', 23, 'ffffffff', GOLD, 1)
frame('Includes_VideoInfo.xml', 'VidInfo_ReviewRow', 'fg/ring20.png', 23, 'ffffffff', GOLD, 1)
frame('Includes_VidMgr.xml', 'VidMgr_PageFG', 'fg/ring20.png', 23, 'ffffffff', GOLD, 1)
# found on the canvas reshoot (2026-12-17): Showcase card ring, Fusion login avatar ring, Fused Glass colour swatch
# the big Showcase card ring: gold, and drawn inside the card (it sat 3 px outside and the list's top edge clipped
# it, user 2026-12-17): ring24 (outer radius 27) inset 1 px = concentric with the r28 card
PSC_RING_OLD = ('<left>-3</left><top>-3</top><width>866</width><height>866</height><texture border="31" '
                'colordiffuse="%s">fg/ring28.png</texture>')
PSC_RING_NEW = ('<left>1</left><top>1</top><width>858</width><height>858</height><texture border="27" '
                'colordiffuse="fg_mark">fg/ring24.png</texture>')
frame(FGS, 'Login_PageFGS', 'fg/circle.png', None, 'ffffffff', GOLD, 1, '<visible>Control.HasFocus(52)</visible>')
frame('Includes_Common.xml', 'AG_FocusFrameAlways', 'focus/outline_3_round.png', 16, '$VAR[AG_Accent]',
      '$VAR[AG_FrameAlways]', 1)
VAR_FA = ('<variable name="AG_FrameAlways"><value condition="$EXP[Aeon_FGlass]">fg_mark</value>'
          '<value>$VAR[AG_Accent]</value></variable><!-- 0.58.12 focussweep: colour picker frame -->\n\t')
# ---- Aeon + Aeon Glass frames (square outlines, shown when Fused Glass is off)
OSQ = 'common/aeon_outline_sq.png'
frame('Includes_MusicInfo.xml', 'MusInfo_ArtistRows', OSQ, 8, 'aeon_white', ACC, 2)
frame(FGS, 'Login_PageClassic', OSQ, 8, 'aeon_white', ACC, 1)
frame('Includes_Misc.xml', 'Login_PageAeon', OSQ, 8, 'aeon_white', ACC, 1)
frame('Includes_Planner.xml', 'Planner_WeekClassic', OSQ, 8, 'aeon_white', ACC, 7)
frame('Includes_FusedPlayer.xml', 'OSD_Bookmarks_Classic', OSQ, 8, 'aeon_white', ACC, 1)
frame('Includes_VidMgr.xml', 'VidMgr_PageAeon', OSQ, 8, 'aeon_white', ACC, 1)
frame('Includes_VidMgr.xml', 'VidMgr_PageAG', OSQ, 8, 'ddffffff', ACC, 1)
frame('Includes_VideoInfo.xml', 'VidInfo_PageFGS', OSQ, 8, 'aeon_white', ACC, 1)
frame('Includes_VideoInfo.xml', 'VidInfo_ReviewRow', OSQ, 8, 'aeon_white', ACC, 1)
frame('Custom_1180_Person.xml', None, 'aeon/psc_frame6.png', 6, 'ffffffff', ACC, 2, '!Skin.HasSetting(aeon.fglass)</visible>')
frame('Custom_1180_Person.xml', None, 'aeon/psc_frame6.png', 3, 'ffffffff', ACC, 2, '!Skin.HasSetting(aeon.fglass)</visible>')
frame('Includes_Aeon_Showcase.xml', 'PSC_Views', 'aeon/psc_frame6.png', 6, 'ffffffff', ACC, 2)
frame('Includes_Aeon_Showcase.xml', 'PSC_Views', 'aeon/psc_frame6.png', 6, 'ffffffff', ACC, 1, tag='bordertexture')


def span(s, inc):
    """(start, end) of every <include name=inc> body (also inc_* prefixes when inc ends with _Tile)"""
    out = []
    for m in re.finditer(r'<include name="(%s[^"]*)">' % re.escape(inc), s):
        if m.group(1) != inc and not inc.endswith('_Tile'):
            continue
        i, depth = m.end(), 1
        for t in re.finditer(r'<include\b[^>]*/>|</include>|<include\b[^>]*>', s[i:]):
            tok = t.group(0)
            if tok == '</include>':
                depth -= 1
            elif not tok.endswith('/>'):
                depth += 1
            if depth == 0:
                out.append((m.end(), i + t.start()))
                break
    return out


def apply_rule(s, inc, old, new, n, vis):
    spans = span(s, inc) if inc else [(0, len(s))]
    assert spans, 'include %s missing' % inc
    done = todo = 0
    for a, b in reversed(spans):
        body = s[a:b]
        pos = [m.start() for m in re.finditer(re.escape(old), body)
               if vis is None or vis in body[m.end():m.end() + 600].split('</control>')[0]]
        posn = [m.start() for m in re.finditer(re.escape(new), body)
                if vis is None or vis in body[m.end():m.end() + 600].split('</control>')[0]]
        todo += len(pos)
        done += len(posn)
        for p in reversed(pos):
            body = body[:p] + new + body[p + len(old):]
        s = s[:a] + body + s[b:]
    assert todo + done >= n, '%s: %s found %d (+%d done), want %d' % (inc, old[:70], todo, done, n)
    return s, todo


def main():
    files = {}

    def get(f):
        if f not in files:
            p = os.path.join(D, f)
            files[f] = [io.open(p, encoding='utf-8').read()]
            files[f].append(files[f][0])
        return files[f]

    total = 0
    for f, inc, old, new, n, vis in R:
        e = get(f)
        e[1], k = apply_rule(e[1], inc, old, new, n, vis)
        total += k
    # Fusion season list
    e = get(FGS)
    s = e[1]
    (a, b), = span(s, 'FGS_FileSeason')
    body = s[a:b]
    if SEASON_BAR[0] in body:
        i = body.index(SEASON_BAR[0])
        j = body.index('</focusedlayout>', i)
        seg = body[i:j].replace(SEASON_BAR[0], SEASON_BAR[1])
        seg = seg.replace('ff0b0d11</textcolor><selectedcolor>ff0b0d11', 'ffffffff</textcolor><selectedcolor>ffffffff')
        seg = seg.replace('b30b0d11</textcolor><selectedcolor>b30b0d11', 'b3ffffff</textcolor><selectedcolor>b3ffffff')
        assert '0b0d11' not in seg, 'dark ink left in the season row'
        body = body[:i] + seg + body[j:]
        total += 1
    assert SEASON_BAR[1] in body
    s = s[:a] + body + s[b:]
    # Search rows: Fusion bar follows Gold focus accent
    sb_old = '<variable name="Srch_BarCol"><value>ffffffff</value></variable>'
    sb_new = ('<variable name="Srch_BarCol"><value condition="$EXP[FGS]">$VAR[FGS_FocusTint]</value>'
              '<value>ffffffff</value></variable>')
    if sb_old in s:
        s = s.replace(sb_old, sb_new)
        total += 1
    assert s.count(sb_new) == 1
    e[1] = s
    # OSD seek ring: gold in both Fused looks
    e = get('Includes_FusedPlayer.xml')
    k_old = '<variable name="FG_SeekRing"><value condition="$EXP[FGS]">fg_mark</value><value>40ffffff</value></variable>'
    k_new = '<variable name="FG_SeekRing"><value>fg_mark</value></variable>'
    if k_old in e[1]:
        e[1] = e[1].replace(k_old, k_new)
        total += 1
    assert e[1].count(k_new) == 1
    # Aeon_FrameAccent variable, next to FGS_FocusTint
    e = get('Includes_Aeon_Glass.xml')
    if '<variable name="Aeon_FrameAccent">' not in e[1]:
        a = e[1].index('<variable name="FGS_FocusTint">')
        e[1] = e[1][:a] + VAR_ACC + e[1][a:]
        total += 1
    assert e[1].count('<variable name="Aeon_FrameAccent">') == 1
    c = get('Includes_Aeon_Showcase.xml')
    (a, b), = span(c[1], 'PSC_Views')
    body = c[1][a:b]
    for col in ('ffffffff', 'fg_mark'):
        if PSC_RING_OLD % col in body:
            assert body.count(PSC_RING_OLD % col) == 1
            body = body.replace(PSC_RING_OLD % col, PSC_RING_NEW)
            total += 1
    assert body.count(PSC_RING_NEW) == 1 and 'fg/ring28.png' not in body
    c[1] = c[1][:a] + body + c[1][b:]
    # info page story cards (AG_FocusRing, white AG_Accent in Fused Glass): pass the gold-in-Fused ring colour
    for f, inc in (('Includes_VideoInfo.xml', 'VidInfo_LowerCards'), ('Includes_MusicInfo.xml', 'MusInfo_AboutCard')):
        c = get(f)
        (a, b), = span(c[1], inc)
        body = c[1][a:b]
        old_ring = '<include content="AG_FocusRing">'
        new_ring = '<include content="AG_FocusRing"><param name="ring" value="$VAR[AG_FrameAlways]"/>'
        if body.count(new_ring) == 0:
            assert body.count(old_ring) == 1, inc
            body = body.replace(old_ring, new_ring)
            total += 1
        assert body.count(new_ring) == 1
        c[1] = c[1][:a] + body + c[1][b:]
    if '<variable name="AG_FrameAlways">' not in e[1]:
        a = e[1].index('<variable name="FGS_FocusTint">')
        e[1] = e[1][:a] + VAR_FA + e[1][a:]
        total += 1
    assert e[1].count('<variable name="AG_FrameAlways">') == 1
    for f, (old, new) in files.items():
        if old != new:
            io.open(os.path.join(D, f), 'w', encoding='utf-8', newline='').write(new)
    print('focussweep: %d changes in %d files' % (total, sum(1 for o, n in files.values() if o != n)))


if __name__ == '__main__':
    main()
