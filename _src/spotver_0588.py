# -*- coding: utf-8 -*-
"""0.58.8 The film's version (International Cut, Director's Cut ...) on the Home spotlight, as a chip right after the
video codec. It was only added to the title TEXT, so a film with a logo never showed it (user, 2026-12-12).

Rows: the Movies spotlight (9421), the poster strip under it (9301), the films of a set (9441). Rule as in the library:
Kodi's version name unless it is the standard one, else the sidecar's edition when the Version chip is on. No chip while
the title text already carries the version (no logo). Repeatable; run from the skin folder, after sidechips_05653.py."""
import io
import re

HOME, SUB, FUSED = '1080i/Includes_Aeon_Home.xml', '1080i/Includes_Aeon_Sub.xml', '1080i/Includes_Fused.xml'
MARK = '<!-- 0.58.8 version chip -->'
B0, B1 = '\t<!-- 0.58.8 version chip of the Home spotlight rows (_src/spotver_0588.py) -->\n', '\t<!-- /0.58.8 version chip -->\n'


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wr(p, t):
    io.open(p, 'w', encoding='utf-8', newline='').write(t)


home, sub, fused = rd(HOME), rd(SUB), rd(FUSED)
CHIP = re.compile(r'<control type="button">(?:(?!</control>).)*?</control>')
home = re.sub(re.escape(MARK) + CHIP.pattern, '', home)
sub = re.sub(re.escape(B0) + '.*?' + re.escape(B1), '', sub, flags=re.S)

pretty = re.search(r'<variable name="Aeon_VerPretty">(.*?)<value>\$VAR\[Aeon_VerStat\]</value></variable>', fused).group(1)
out = B0
for c in ('9301', '9421', '9441'):
    li = 'Container(%s).ListItem' % c
    name = li + '.VideoVersionName'
    movie = 'String.IsEqual(%s.DBType,movie)' % li
    has = ('%s + !String.IsEmpty(%s) + !String.StartsWith(%s,Standard) + !String.IsEqual(%s,$LOCALIZE[40400]) + !String.IsEqual(%s,NONE)'
           % (movie, name, name, name, name))
    side = ('%s + Skin.HasSetting(aeon.chip.edition) + Skin.HasSetting(aeon.mi.sidecar) + String.IsEqual(Window(Home).Property(aeon.mi.path),%s.FileNameAndPath)'
            ' + !String.IsEmpty(Window(Home).Property(aeon.mi.edition))' % (movie, li))
    # the title text (no logo) already names the version: Aeon_Ver / Aeon_Ver9301
    text = {'9301': '![$EXP[Aeon_SIDHasLogo9301]]',
            '9421': '[Skin.HasSetting(aeon.nologos) | String.IsEmpty({0}.Art(clearlogo)) | [!String.IsEmpty(Window(Home).Property(aeon.sp2.nologo))'
                    ' + String.IsEqual({0}.Art(clearlogo),Window(Home).Property(aeon.sp2.nologo))]]'.format(li)}.get(c)
    intitle = '![%s + [System.GetBool(videolibrary.flattenversions) | !%s.HasVideoVersions]]' % (text, li) if text else ''
    out += '\t<expression name="Aeon_VerName_%s">%s</expression>\n' % (c, has)
    out += '\t<expression name="Aeon_VerChip_%s">[$EXP[Aeon_VerName_%s]%s] | [![$EXP[Aeon_VerName_%s]] + %s]</expression>\n' % (
        c, c, ' + ' + intitle if intitle else '', c, side)
    out += '\t<variable name="Aeon_VerChipL_%s">%s<value condition="$EXP[Aeon_VerName_%s]">$INFO[%s]</value><value>$INFO[Window(Home).Property(aeon.mi.edition)]</value></variable>\n' % (
        c, pretty.replace('(ListItem.', '(%s.' % li), c, name)
    n = 0

    def add(m):
        global n
        t = m.group(0)
        if 'Property(aeon.mi.vcodec)][/UPPERCASE]' not in t or 'aeon.mi.path),%s.FileNameAndPath' % li not in t:
            return t
        new = re.sub(r'<label>.*?</label>', lambda _: '<label>[UPPERCASE]$VAR[Aeon_VerChipL_%s][/UPPERCASE]</label>' % c, t, count=1)
        vis = re.search(r'<visible>\[(!?\$EXP\[Aeon_VGlass\] \+ )?Skin\.HasSetting\(aeon\.mi\.sidecar\).*?</visible>', new)
        new = new.replace(vis.group(0), '<visible>%s[$EXP[Aeon_VerChip_%s]]</visible>' % (vis.group(1) or '', c))
        n += 1
        return t + MARK + new
    home = CHIP.sub(add, home)
    print(c, n)
    assert n == (2 if c == '9441' else 1)
out += B1
i = sub.index('\t<variable name="Aeon_Ver9411">')
wr(SUB, sub[:i] + out + sub[i:])
wr(HOME, home)
