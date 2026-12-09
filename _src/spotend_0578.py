# -*- coding: utf-8 -*-
"""0.57.8 (2026-12-09): the Home spotlights (menu item 9421-9423 and the focused strip item 9301-9303) showed only
the running time. A chip after it now says when the film / episode / music video ends if started now
("ENDS AT 03:10"), and for a started one "IN PROGRESS  ·  ENDS AT 03:10" (EndTimeResume), like the library views.
Strings 31361 In progress, 31702 Ends at (no new texts). Idempotent; run after Home generators.
"""
import io
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
HOME = os.path.join(ROOT, '1080i', 'Includes_Aeon_Home.xml')
SUB = os.path.join(ROOT, '1080i', 'Includes_Aeon_Sub.xml')
SFX = {'movies': 9421, 'tv': 9422, 'music': 9423, 'smovies': 9301, 'stv': 9302, 'smusic': 9303}
MARK = '<!-- 0.57.8 spotend -->'


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wr(p, t):
    io.open(p, 'w', encoding='utf-8', newline='').write(t)


def var(sfx, cid):
    c = 'Container(%d).ListItem' % cid
    return ('\t<variable name="Aeon_SP2End_%s">%s\n'
            '\t\t<value condition="%s.IsResumable">[UPPERCASE]$LOCALIZE[31361]  ·  $LOCALIZE[31702] $INFO[%s.EndTimeResume][/UPPERCASE]</value>\n'
            '\t\t<value>[UPPERCASE]$LOCALIZE[31702] $INFO[%s.EndTime][/UPPERCASE]</value>\n'
            '\t</variable>\n') % (sfx, MARK, c, c, c)


def chip(line, sfx, cid):
    c = 'Container(%d).ListItem' % cid
    vis = ('Integer.IsGreater(%s.Duration(mins),0) + [String.IsEqual(%s.DBType,movie) | String.IsEqual(%s.DBType,episode)'
           ' | String.IsEqual(%s.DBType,musicvideo)]') % (c, c, c, c)
    new = line.replace('$VAR[Aeon_SP2Dur_%s]' % sfx, '$VAR[Aeon_SP2End_%s]' % sfx)
    new = re.sub(r'<visible>Integer\.IsGreater\(Container\(\d+\)\.ListItem\.Duration\(mins\),0\)</visible>',
                 '<visible>%s</visible>' % vis, new, count=1)
    assert vis in new, sfx
    return new.rstrip('\r\n') + MARK


def main():
    sub = rd(SUB)
    nl = '\r\n' if '\r\n' in sub else '\n'
    nv = 0
    for sfx, cid in SFX.items():
        if 'name="Aeon_SP2End_%s"' % sfx in sub:
            continue
        m = re.search(r'\t<variable name="Aeon_SP2Dur_%s">.*?</variable>\r?\n' % sfx, sub, re.S)
        assert m, sfx
        sub = sub[:m.end()] + var(sfx, cid).replace('\n', nl) + sub[m.end():]
        nv += 1
    wr(SUB, sub)

    home = rd(HOME)
    lines = home.splitlines(True)
    out, nc = [], 0
    for ln in lines:
        out.append(ln)
        for sfx, cid in SFX.items():
            if 'label>$VAR[Aeon_SP2Dur_%s]</label>' % sfx in ln:
                if 'Aeon_SP2End_%s' % sfx in home:
                    continue
                end = '\r\n' if ln.endswith('\r\n') else '\n'
                out.append(chip(ln, sfx, cid) + end)
                nc += 1
    home = ''.join(out)
    # the chip rows end at x 1620 and a long row cut its last chip (Basic Instinct: COMMENTARY): run them out to
    # x 1800, the clock's right edge (nothing else is at their height)
    old = '<left>120</left><top>%s</top><width>1500</width><height>34</height><orientation>horizontal</orientation>'
    nw = 0
    for top in ('306', '316', '350', '360'):
        nw += home.count(old % top)
        home = home.replace(old % top, (old % top).replace('<width>1500</width>', '<width>1680</width>'))
    wr(HOME, home)
    print('spotend: variables %d, chips %d, rows widened %d' % (nv, nc, nw))


if __name__ == '__main__':
    main()
