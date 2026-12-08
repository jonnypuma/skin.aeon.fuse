"""0.57.1 cardspace (user, 2026-12-06, canvas notes on Showcase / Wall: "why is the ratings, chips etc so cramped? there
is room to space them out more vertically"; on the Episode wall: "why the gap between the title and air date? it cramps
up the mediainfo below, instead it could be spaced out better vertically and give some breathing room between rows"):
the left column of the info card in Showcase 523, Wall 520, Landscape wall 521 and views 525 / 526 had its four lines
(ratings + facts, Ends + status, subtitles / chapters chips, media chips) 34 px apart under an empty band.
- With the name shown (no clearlogo): 523 / 521 / 525 spread them to 872 / 912 / 950 / 990 (were 874 / 908 / 942 /
  982); 520 / 526 have no more room and keep theirs.
- With the clearlogo (the name hidden): the lines start 42 under the kicker and stand 44 apart (were 34 apart, 60
  under the kicker): the group's logo slide plus a slide per line.
Run after chipclip_0571. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
# view: (old tops ratings/ends/status/media, new tops without logo, logo target tops)
VIEWS = {
    '523': ((874, 908, 942, 982), (872, 912, 950, 990), (826, 870, 914, 960)),
    '521': ((874, 908, 942, 982), (872, 912, 950, 990), (826, 870, 914, 960)),
    '525': ((874, 908, 942, 982), (872, 912, 950, 990), (826, 870, 914, 960)),
    '520': ((886, 920, 954, 994), (886, 920, 954, 994), (848, 892, 936, 982)),
    '526': ((896, 930, 964, 1004), (896, 930, 964, 1004), (858, 902, 946, 992)),
}


def span(s, start):
    d = 0
    for m in re.finditer(r'<control\b|</control>', s[start:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return start + m.end()


def main():
    s = open(F, encoding='utf-8').read()
    if '<!-- cardspace -->' in s:
        print('already done')
        return
    for v, (old, new, logo) in VIEWS.items():
        a = s.index('<include name="FG_V%s_View">' % v)
        b = s.index('\n\t</include>', a)
        t = s[a:b]
        m = re.search(r'<control type="group"><animation effect="slide" start="0,0" end="0,(-?\d+)" time="0" condition="(\$EXP\[FG_L_LogosOn\][^"]*)">Conditional</animation>', t)
        cond = m.group(2)
        g0, g1 = m.start(), span(t, m.start())
        g = t[g0:g1]
        group_slide = logo[3] - new[3]          # media moves with the group only
        g = g.replace(m.group(0), m.group(0).replace('end="0,%s"' % m.group(1), 'end="0,%d"' % group_slide), 1)
        for o, n, l in zip(old, new, logo):
            extra = (l - n) - group_slide
            anim = ('<animation effect="slide" start="0,0" end="0,%d" time="0" condition="%s">Conditional</animation>' % (extra, cond)) if extra else ''
            pat = re.compile(r'(<control type="grouplist">(?:<!--[^>]*-->)?<left>120</left><top>)%d(</top>)' % o)
            g, k = pat.subn(lambda mm: mm.group(1) + str(n) + mm.group(2) + anim, g)
            assert k >= 1, (v, o)
        g = g.replace('<control type="group">', '<control type="group"><!-- cardspace -->', 1)
        s = s[:a] + t[:g0] + g + t[g1:] + s[b:]
        print(v, 'ok')
    open(F, 'w', encoding='utf-8', newline='').write(s)


if __name__ == '__main__':
    main()
