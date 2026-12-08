# -*- coding: utf-8 -*-
"""0.57.7 gold focus rings on the information page's actor photos and posters (Fused Glass). The user, 2026-12-08:
"the outline highlight color around actor thumbs should have gold highlight color instead of white, same for posters
on the information pages."

The gold is fg_mark (ffe8b04b, the Fused Glass accent of progress, menu mark and unwatched dot). Includes_VideoInfo.xml:
- Fused Glass style page (VidInfo_PageFGS): the cast photo ring (aeon/ring_cast.png) and the poster rings (fg/ring16.png)
  of list 50 (cast / a set's films, both twins of castrow_0577.py), 9301 and 9302 (Recommended, Similar): white -> gold;
- the rounded online rows (VidInfo_OnlineItem, fg/ring16.png, Aeon_RoundInfo only): white -> gold;
- the classic page's cast photo ring (VidInfo_CastItem, Aeon Glass / Fused Glass: $VAR[Aeon_Accent]) and the ring of
  a set's films (AG_FocusRing, $VAR[AG_Accent]): $VAR[VidInfo_RingGold] / $VAR[VidInfo_RingGoldAG] = gold where the
  page is rounded (Aeon_RoundInfo), the theme's accent as before elsewhere. AG_FocusRing (Includes_Common.xml) gets a
  `ring` param for that, default $VAR[AG_Accent] (every other use unchanged).
The Aeon looks keep their accent frames; the reviews row (9303, text cards) keeps its outline.
The person page's poster ring (person_0576.py focus_ring, round looks) is gold in its generator.
Repeatable; run after the information page generators (castrow_0577.py may run before or after)."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
X = os.path.join(HERE, '..', '1080i')
MARK = '<!-- 0.57.7 ringgold -->'
GOLD = 'fg_mark'
VARS = ('\t<variable name="VidInfo_RingGold"><value condition="$EXP[Aeon_RoundInfo]">fg_mark</value><value>$VAR[Aeon_Accent]</value></variable>%s\n'
        '\t<variable name="VidInfo_RingGoldAG"><value condition="$EXP[Aeon_RoundInfo]">fg_mark</value><value>$VAR[AG_Accent]</value></variable>%s\n'
        % (MARK, MARK))


def rw(name, fn):
    p = os.path.join(X, name)
    s = io.open(p, encoding='utf-8', newline='').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='').write(t)


def common(s):
    """AG_FocusRing and AG_FocusRing_L: the ring colour as a param (default as before)"""
    for name in ('AG_FocusRing', 'AG_FocusRing_L'):
        i = s.index('<include name="%s">' % name)
        e = s.index('</include>', s.index('</definition>', i))
        block = s[i:e]
        if '<param name="ring">' not in block:
            acc = '$VAR[AG_Accent]' if name == 'AG_FocusRing' else '$VAR[AG_Accent_L]'
            new = block.replace('<param name="r">20</param>', '<param name="r">20</param>\n\t\t<param name="ring">%s</param>' % acc, 1)
            new = new.replace('colordiffuse="%s">aeon/ring_$PARAM[r].png' % acc, 'colordiffuse="$PARAM[ring]">aeon/ring_$PARAM[r].png', 1)
            assert new.count('$PARAM[ring]') == 1, name
            s = s[:i] + new + s[e:]
    return s


def videoinfo(s):
    s = s.replace('colordiffuse="ffffffff">fg/ring16.png', 'colordiffuse="%s">fg/ring16.png' % GOLD)
    s = s.replace('colordiffuse="ffffffff">aeon/ring_cast.png', 'colordiffuse="%s">aeon/ring_cast.png' % GOLD)
    s = s.replace('colordiffuse="$VAR[Aeon_Accent]">aeon/ring_cast.png', 'colordiffuse="$VAR[VidInfo_RingGold]">aeon/ring_cast.png')
    if '<param name="ring" value="$VAR[VidInfo_RingGoldAG]"/>' not in s:
        s, n = re.subn(r'(<include content="AG_FocusRing" condition="\$PARAM\[focused\]">\s*<param name="r" value="16"/>\s*'
                       r'<param name="visible" value="Control\.HasFocus\(50\)"/>)',
                       lambda m: m.group(1) + '\n\t\t\t\t\t<param name="ring" value="$VAR[VidInfo_RingGoldAG]"/>', s, count=1)
        assert n == 1, 'set films ring include'
    assert s.count('<param name="ring" value="$VAR[VidInfo_RingGoldAG]"/>') == 1, 'set films ring'
    s = re.sub(r'\t<variable name="VidInfo_RingGold(?:AG)?">[^\n]*\n', '', s)
    s = s.replace('</includes>', VARS + '</includes>', 1)
    assert 'colordiffuse="ffffffff">fg/ring16.png' not in s and s.count('colordiffuse="fg_mark">aeon/ring_cast.png') == 2
    return s


def main():
    rw('Includes_Common.xml', common)
    rw('Includes_VideoInfo.xml', videoinfo)
    print('gold rings written')


if __name__ == '__main__':
    main()
