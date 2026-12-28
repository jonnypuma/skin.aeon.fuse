# -*- coding: utf-8 -*-
"""0.59.1 Fused Glass and Fusion library views: the plot under a title ends on a whole line. In Banner list, Compact list
and the views with a second row of chips the column of facts could be taller than its space, and the plot was cut in the
middle of a line (seen in Banner list 2026-12-27: The Dutchman, two rows of chips; with a studio logo below it).
For every vertical column with a plot in FG_V<n>_View the space left is worked out per kind of title (film, episode,
other) with and without a tagline, every row shown; the text box gets that many whole lines (36 px), as one box per
height. Banner list: the studio logo moves to the lower right corner of the card (seasons keep it lower left, their plot
is on the right), so the column has the whole card and the plot runs beside the logo.
Run after the fg_lib chain, bannerplot_05653.py and mediagate; press etc. do not matter. Repeatable."""
import io
import os
import re
import xml.etree.ElementTree as E

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '1080i', 'Includes_Fused.xml')
LINE = 36                                        # lb_body_24: 24 px, line spacing 1.25, as drawn on the box
LAST = 7                                         # the last line needs no spacing under it: 68 px hold two lines
ATOM = re.compile(r'\$EXP\[[^\]]*\]|[A-Za-z][\w.]*\((?:[^()]|\([^()]*\))*\)(?:\.[\w.]+(?:\([^()]*\))?)*')
KINDS = (('movie', '[String.IsEqual(Container({n}).ListItem.DBType,movie) | String.IsEqual(Container({n}).ListItem.DBType,musicvideo)]'),
         ('episode', 'String.IsEqual(Container({n}).ListItem.DBType,episode)'),
         ('tvshow', '![String.IsEqual(Container({n}).ListItem.DBType,movie) | String.IsEqual(Container({n}).ListItem.DBType,musicvideo) | String.IsEqual(Container({n}).ListItem.DBType,episode)]'))
TAG = ('[String.IsEmpty(Container({n}).ListItem.Tagline) | !$EXP[Aeon_TagOn]]', '!String.IsEmpty(Container({n}).ListItem.Tagline) + $EXP[Aeon_TagOn]')
STUDIO = 'FG_L522_StudioOn'
BOX = r'<control type="textbox"><width>\d+</width><height>\d+</height><font>lb_body_24</font>(?:(?!</control>).)*?<label>(?:\$VAR\[FG_SPlot_(\d+)\]|\$INFO\[Container\((\d+)\)\.ListItem\.Plot\])</label>(?:(?!</control>).)*?</control>'


def shown(cond, kind, tag, n):
    """is a row there? Every fact is taken as known, so the answer is the tallest column that can happen"""
    def atom(m):
        s = m.group(0)
        k = re.search(r'Container\((\d+)\)\.ListItem\.DBType,(\w+)\)', s)
        if k:
            return ' 1 ' if k[2] == kind and k[1] == n else ' 0 '
        if 'IsEmpty' in s:
            return (' 0 ' if tag else ' 1 ') if 'Tagline' in s else ' 0 '
        return ' 0 ' if 'HasSetting' in s else ' 1 '
    s = ATOM.sub(atom, cond)
    s = s.replace('[', '(').replace(']', ')').replace('!', ' not ').replace('+', ' and ').replace('|', ' or ')
    return bool(eval(s))                          # only 0, 1, not, and, or, brackets are left


def undo(t):
    def back(m):
        one = re.search(r'<control type="textbox">.*?</control>', m.group(3), re.S).group(0)
        one = re.sub(r'<visible>[^<]*</visible><!--pf-->', '', one)
        one = re.sub(r'<width>\d+</width><height>\d+</height>', '<width>%s</width><height>%s</height>' % (m.group(1), m.group(2)), one, count=1)
        return one
    t = re.sub(r'<!--pf w=(\d+) h=(\d+)-->(.*?)<!--/pf-->', back, t, flags=re.S)
    t = re.sub(r'\t<expression name="%s">.*?</expression>\n' % STUDIO, '', t)
    t = re.sub(r'<!--pfs-->.*?<!--/pfs-->', '', t, flags=re.S)
    return t.replace('<visible>String.IsEqual(Container(522).ListItem.DBType,season)</visible><!--pfv-->', '')


def studio(seg):
    """Banner list: the studio logo of everything but a season to the lower right; returns the segment and the condition"""
    out, conds = seg, []
    for m in re.finditer(r'<control type="(image|label)"><left>776</left><top>942</top><width>200</width><height>70</height>.*?</control>', seg, re.S):
        c = m.group(0)
        vis = re.findall(r'<visible>([^<]*)</visible>', c)
        assert len(vis) == 1
        conds.append(vis[0])
        r = c.replace('<left>776</left>', '<left>1572</left>').replace('<aspectratio align="left"', '<aspectratio align="right"').replace('<align>left</align>', '<align>right</align>')
        assert r.count('right') == c.count('right') + 1
        r = r.replace('<visible>', '<visible>!String.IsEqual(Container(522).ListItem.DBType,season)</visible><visible>', 1)
        old = c.replace('<visible>', '<visible>String.IsEqual(Container(522).ListItem.DBType,season)</visible><!--pfv--><visible>', 1)
        out = out.replace(c, old + '<!--pfs-->' + r + '<!--/pfs-->')
    assert len(conds) == 2
    return out, '[%s] | [%s]' % tuple(conds)


def main():
    t = undo(io.open(P, encoding='utf-8').read())
    a = t.index('<include name="FG_V522_View">')
    b = t.index('\t</include>\n', a)
    seg, cond = studio(t[a:b])
    seg = re.sub(r'(<control type="grouplist"><left>776</left><top>552</top><width>996</width><height>)\d+(</height>)', r'\g<1>460\2', seg)
    t = t[:a] + seg + t[b:]
    a = t.rindex('\n', 0, a) + 1
    t = t[:a] + '\t<expression name="%s">%s</expression>\n' % (STUDIO, cond) + t[a:]
    pieces, pos, count = [], 0, 0
    for v in re.finditer(r'<include name="(FG_V\d+_View)">.*?\n\t</include>\n', t, re.S):
        root = E.fromstring(v.group(0))
        cols = [g for g in root.iter('control') if g.get('type') == 'grouplist' and g.findtext('orientation') == 'vertical'
                and any(c.get('type') == 'textbox' for c in g.findall('control'))]
        boxes = [m for m in re.finditer(BOX, v.group(0), re.S)]
        for g in cols:
            tb = [c for c in g.findall('control') if c.get('type') == 'textbox'][0]
            lab, w, h = tb.findtext('label'), int(tb.findtext('width')), int(tb.findtext('height'))
            hit = [m for m in boxes if '<label>%s</label>' % lab in m.group(0) and '<width>%d</width><height>%d</height>' % (w, h) in m.group(0)]
            if len(hit) != 1:
                print('  %s %s: %d boxes, left alone' % (v.group(1), lab, len(hit)))
                continue
            n = hit[0].group(1) or hit[0].group(2)
            room, gap = int(g.findtext('height')), int(g.findtext('itemgap') or 0)
            wide = v.group(1) == 'FG_V522_View' and room == 460
            #  Low list (527) opens with shows only: no chips there, so the column has room for more than the old two lines
            cap = 6 if wide else 5 if v.group(1) == 'FG_V527_View' else (h + LAST) // LINE
            lines = {}
            for kind, kc in KINDS:
                for tag in (0, 1):
                    used = sum(int(c.findtext('height')) + gap for c in g.findall('control') if c is not tb
                               and all(shown(x.text, kind, tag, n) for x in c.findall('visible')))
                    lines.setdefault(max(1, min(cap, (room - used + LAST) // LINE)), []).append((kc, tag))
            print('  %-13s %-5s %d x %d ->' % (v.group(1), n, w, h), {k: len(x) for k, x in lines.items()})
            if [k * LINE for k in lines] == [h]:
                continue
            out = []
            for k, combos in sorted(lines.items(), reverse=True):
                both = [kc for kc, tag in combos if tag == 0 and (kc, 1) in combos]
                ors = ['[%s]' % kc for kc in both] + ['[%s + %s]' % (kc, TAG[tag]) for kc, tag in combos if kc not in both]
                need = '' if len(combos) == 6 else ' | '.join(ors).format(n=n)
                for width, st in (((776, '$EXP[%s]' % STUDIO), (w, '!$EXP[%s]' % STUDIO)) if wide else ((w, ''),)):
                    box = hit[0].group(0).replace('<width>%d</width><height>%d</height>' % (w, h), '<width>%d</width><height>%d</height>' % (width, k * LINE), 1)
                    add = ''.join('<visible>%s</visible><!--pf-->' % x for x in (need, st) if x)
                    out.append(box[:-len('</control>')] + add + '</control>')
            s = v.start() + hit[0].start()
            pieces.append((s, v.start() + hit[0].end(), '<!--pf w=%d h=%d-->%s<!--/pf-->' % (w, h, ''.join(out))))
            count += 1
    for s, e, new in sorted(pieces, reverse=True):
        t = t[:s] + new + t[e:]
    E.fromstring(t.encode('utf-8'))
    io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
    print('plot boxes fitted:', count)


if __name__ == '__main__':
    main()
