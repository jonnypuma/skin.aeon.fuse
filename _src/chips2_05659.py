# -*- coding: utf-8 -*-
"""0.56.59 chips2: the information page's chips on two lines (the user, 2026-11-29: "sure add it"); with the frame rate
and bit depth chips on (fpsbits_05659) the one row ran out of room and cut the last chips off.
- Line 1, the picture and the sound: resolution, aspect, HDR / Dolby Vision profile, audio, channels, source, format,
  video codec, then frame rate and bit depth (moved up beside the codec).
- Line 2, the file: edition, container, bitrate, size, subtitles, chapters, commentary, 3D.
- Line 2 only shows when one of its chips does ($EXP[VidInfo_Chips2] / $EXP[VidInfo_Chips2F]); then the page makes
  room for it:
  classic page (Aeon, Aeon Glass, Fused Glass): the hero card grows 42 px (a 562 px twin of its card and art), the
  buttons and the studio logo move down 42, and everything under the hero moves down 42;
  Fusion: the plot box, the progress line and its labels move down 42 (the buttons stay; there is room).
Run after fpsbits_05659.py and chevclassic_05659.py. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_VideoInfo.xml')
MARK = '0.56.59 chips2'
STEP = 42
LINE2 = ('aeon.mi.edition', 'aeon.mi.container', 'aeon.mi.bitrate', 'aeon.mi.size', 'aeon.mi.subs', 'aeon.mi.chapters',
         'skin.aeon.fuse 32662', '>[UPPERCASE]3D[/UPPERCASE]<')
LATE = ('aeon.mi.fps', 'aeon.mi.bitdepth')


def buttons(inner):
    """the chip buttons of a grouplist (no nested controls in a chip)"""
    return re.findall(r'<control type="button">.*?</control>', inner, re.S)


def vis_of(b):
    v = re.findall(r'<visible>(.*?)</visible>', b, re.S)
    return ' + '.join('[%s]' % x for x in v) if v else 'true'


def split(gl):
    """gl: the whole chips grouplist; -> (line 1 grouplist, line 2 chips, expression of line 2)"""
    bs = buttons(gl)
    l1 = [b for b in bs if not any(k in b for k in LINE2)]
    l2 = [b for b in bs if any(k in b for k in LINE2)]
    late = [b for b in l1 if any(k in b for k in LATE)]
    l1 = [b for b in l1 if b not in late]
    # the frame rate / bit depth chips right after the video codec ones
    k = max(i for i, b in enumerate(l1) if 'aeon.mi.vcodec' in b) + 1
    l1 = l1[:k] + late + l1[k:]
    head = gl[:gl.index('<control type="button">')]
    tail = gl[gl.rindex('</control>', 0, len(gl) - len('</control>')) + len('</control>'):]
    expr = ' | '.join('[%s]' % vis_of(b) for b in l2)
    return head, l1, l2, tail, expr


def find_gl(s, start, width):
    i = s.rfind('<control type="grouplist">', 0, s.index('<width>%d</width><height>34</height><orientation>horizontal</orientation>' % width, start))
    # the grouplist ends at the first </control> after its last chip
    j = i
    depth = 0
    for m in re.finditer(r'<control[ >]|</control>', s[i:]):
        depth += 1 if m.group(0) != '</control>' else -1
        if depth == 0:
            j = i + m.end()
            break
    return i, j


s = io.open(P, encoding='utf-8').read()
if MARK not in s:
    exprs = []
    # ------------------------------------------------------------------ classic hero
    a = s.index('<include name="VidInfo_Hero">')
    i, j = find_gl(s, a, 1290)
    head, l1, l2, tail, expr = split(s[i:j])
    exprs.append('\t<expression name="VidInfo_Chips2">%s</expression><!-- %s -->\n' % (expr, MARK))
    line2 = ('<control type="image"><width>10</width><height>8</height><visible>$EXP[VidInfo_Chips2]</visible></control>'
             '<control type="grouplist"><width>1290</width><height>34</height><orientation>horizontal</orientation><itemgap>8</itemgap>'
             '<usecontrolcoords>true</usecontrolcoords><visible>$EXP[VidInfo_Chips2]</visible><!-- %s: line 2 -->%s</control>'
             % (MARK, ''.join(l2)))
    s = s[:i] + head + ''.join(l1) + '</control>' + line2 + s[j:]
    # the text column's grouplist room
    a = s.index('<include name="VidInfo_Hero">')
    old = '<height>310</height>'
    k = s.index(old, a)
    s = s[:k] + '<height>%d</height>' % (310 + STEP) + s[k + len(old):]
    # the card and its art: a 562 px twin while line 2 shows
    a = s.index('<include name="VidInfo_Hero">')
    bs = s.index('<include>AG_Card</include>', a)
    be = s.index('<!-- poster -->', bs)
    bg = s[bs:be].rstrip('\t')
    tall = bg.replace('<height>520</height>', '<height>%d</height>' % (520 + STEP))
    grp = '<control type="group"><left>0</left><top>0</top><width>1700</width><height>%d</height><visible>%s</visible>%s</control>\n\t\t\t'
    s = s[:bs] + (grp % (520, '!$EXP[VidInfo_Chips2]', bg)) + (grp % (520 + STEP, '$EXP[VidInfo_Chips2]', tall)) + s[be:]
    slide = ('<animation effect="slide" start="0,0" end="0,%d" time="0" condition="$EXP[VidInfo_Chips2]">Conditional</animation><!-- %s -->'
             % (STEP, MARK))
    # studio logo + buttons
    a = s.index('<include name="VidInfo_Hero">')
    k = s.index('<left>1352</left>', a)
    k = s.index('>', s.rindex('<control type="image"', a, k)) + 1
    s = s[:k] + slide + s[k:]
    a = s.index('<include name="VidInfo_Buttons">')
    k = s.index('<control type="grouplist" id="9000">', a) + len('<control type="grouplist" id="9000">')
    s = s[:k] + slide + s[k:]
    # everything under the hero
    a = s.index('<include name="VidInfo_PageClassic">')
    k = s.index('<include>VidInfo_LowerCards</include>', a)
    e = s.index('<include>VidInfo_OnlineRows</include>', k)
    e = s.index('</control>', e) + len('</control>')
    s = s[:k] + '<control type="group">' + slide + s[k:e] + '</control>' + s[e:]
    # ------------------------------------------------------------------ Fusion
    a = s.index('<include name="VidInfo_PageFGS">')
    i, j = find_gl(s, a, 1340)
    head, l1, l2, tail, expr = split(s[i:j])
    exprs.append('\t<expression name="VidInfo_Chips2F">%s</expression><!-- %s -->\n' % (expr, MARK))
    line2 = ('<control type="grouplist"><left>480</left><top>%d</top><width>1340</width><height>34</height><orientation>horizontal</orientation>'
             '<itemgap>8</itemgap><usecontrolcoords>true</usecontrolcoords><visible>$EXP[VidInfo_Chips2F]</visible><!-- %s: line 2 -->%s</control>'
             % (352 + STEP, MARK, ''.join(l2)))
    s = s[:i] + head + ''.join(l1) + '</control>' + line2 + s[j:]
    slidef = ('<animation effect="slide" start="0,0" end="0,%d" time="0" condition="$EXP[VidInfo_Chips2F]">Conditional</animation><!-- %s -->'
              % (STEP, MARK))
    a = s.index('<include name="VidInfo_PageFGS">')
    b = s.index('</include>\n', a)
    t = s[a:b]
    n = 0
    for left, top in (('464', '400'), ('480', '408'), ('480', '556'), ('480', '572'), ('880', '572'), ('480', '550')):
        pat = re.compile(r'(<control type="\w+"(?: id="\d+")?><left>%s</left><top>%s</top>)' % (left, top))
        t, k = pat.subn(lambda m: m.group(1) + slidef, t)
        n += k
    assert n == 9, n
    s = s[:a] + t + s[b:]
    v = s.index('\t<variable name="VidInfo_CastHeader">')
    s = s[:v] + ''.join(exprs) + s[v:]
    io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('ok')
