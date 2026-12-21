# -*- coding: utf-8 -*-
"""0.58.12 the user, 2026-12-17 on the box: "the 4K chip is extremely wide" -> "Hide quality names".

Metadata Updatarr names a film's Kodi video versions by quality when the files carry no edition ("4K", "4K DV/HDR",
"1080p", "4K DV/HDR10+", "720p HDR", "SD"). The Fused Glass List view (FG_V510_View) showed that name in the version
chip, so the row said 4K twice (version chip + resolution chip) and the chip got the 260 px fallback width.

Now a version name that starts with a resolution (FG_VerQuality) counts as no version: no version chip, the chips
after it keep their place, and the Curator sidecar edition shows instead when there is one (FG_VerStat). Applies to
every version check in Includes_Fused.xml (the List view rows, its info panel and the verfit width buckets).
Aeon views too (user, same day: "also hide quality names in the Aeon views"): every version check of the rows, the info
line and the bar in Includes_Aeon_Video.xml / Includes_Aeon_Views2.xml (Aeon_Row, Aeon_V_Info, Aeon_V_Bar, Aeon_VerStat,
Aeon_VerB_li, Aeon_VerInline). The version pickers on the poster (5101 / 5104, views 522 / 524) keep every name: they
list versions, and show resolution + source under the name anyway. Home spotlights and info pages are not touched.
Run late in the chain: after verfit_0577.py and the chipfit step (it adds a check to the conditions they write), before
plotnav_05812.py. Repeatable: takes out its own changes first."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, '..', '1080i', 'Includes_Fused.xml'))
AEON = [('Includes_Aeon_Video.xml', 24), ('Includes_Aeon_Views2.xml', 5)]
MARK = '<!-- 0.58.12 qualver -->'
N = '!String.IsEqual(ListItem.VideoVersionName,NONE)'
ADD = ' + !$EXP[FG_VerQuality]'
V = 'ListItem.VideoVersionName'
QUAL = ' | '.join('String.StartsWith(%s,%s)' % (V, r) for r in ('4K', '2160p', 'UHD', '1080p', '1080i', '720p', 'SD'))
EXPR = '\t<expression name="FG_VerQuality">%s</expression>%s\n' % (QUAL, MARK)
STAT = ('\t<variable name="FG_VerStat"><value condition="!String.IsEmpty(%s) + !String.StartsWith(%s,Standard) + %s%s">'
        '$INFO[%s]</value><value condition="String.IsEqual(ListItem.DBType,movie) + Skin.HasSetting(aeon.chip.edition) + '
        'Skin.HasSetting(aeon.mi.sidecar) + String.IsEqual(Window(Home).Property(aeon.mi.path),ListItem.FileNameAndPath) + '
        '!String.IsEmpty(Window(Home).Property(aeon.mi.edition))">$INFO[Window(Home).Property(aeon.mi.edition)]</value>'
        '</variable>%s\n' % (V, V, N, ADD, V, MARK))
NAME = ('\t<variable name="FG_VerName"><value condition="!$EXP[FG_VerQuality]">$INFO[%s]</value></variable>%s\n' % (V, MARK))


def undo(s):
    s = re.sub(r'\t<(?:expression|variable) name="FG_Ver(?:Quality|Stat|Name)">[^\n]*' + re.escape(MARK) + r'\n', '', s)
    s = s.replace(N + ADD, N)
    s = s.replace('<value>$VAR[FG_VerStat]</value></variable>', '<value>$VAR[Aeon_VerStat]</value></variable>')
    return s.replace('[UPPERCASE]$VAR[FG_VerName][/UPPERCASE]', '[UPPERCASE]$INFO[%s][/UPPERCASE]' % V)


def main():
    s = undo(io.open(P, encoding='utf-8').read())
    n = s.count(N)
    s = s.replace(N, N + ADD)
    pretty = re.search(r'<variable name="Aeon_VerPretty">[^\n]*?<value>\$VAR\[Aeon_VerStat\]</value></variable>', s)
    assert pretty, 'Aeon_VerPretty'
    s = s[:pretty.start()] + pretty.group(0).replace('$VAR[Aeon_VerStat]', '$VAR[FG_VerStat]') + s[pretty.end():]
    k = s.count('[UPPERCASE]$INFO[%s][/UPPERCASE]' % V)
    s = s.replace('[UPPERCASE]$INFO[%s][/UPPERCASE]' % V, '[UPPERCASE]$VAR[FG_VerName][/UPPERCASE]')
    s = s.replace('</includes>', EXPR + STAT + NAME + '</includes>', 1)
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('version checks: %d, card labels: %d' % (n, k))
    for name, want in AEON:
        f = os.path.join(os.path.dirname(P), name)
        a = io.open(f, encoding='utf-8').read().replace(N + ADD, N)
        assert a.count(N) == want, (name, a.count(N), want)
        io.open(f, 'w', encoding='utf-8', newline='\n').write(a.replace(N, N + ADD))
        print('%s: %d version checks' % (name, want))


if __name__ == '__main__':
    main()
