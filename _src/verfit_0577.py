# -*- coding: utf-8 -*-
"""0.57.7 the version chip of the Fused Glass List rows (510) fits its name. The user, 2026-12-08, on the box: "why is
the remastered chip so wide and not fitted to the text?"

Why it was wide: nothing in a Kodi list row sizes itself to its text, so rowsver_05653.py gave the chip one fixed
slot of 260 px (room for UNRATED DIRECTOR'S CUT) and slid the media chips after it by -149 instead of -419.

Now: every version name the skin knows (rowsver_05653.NAMES, their written-out forms, Kodi's own English version
names 40401-40436) is measured in capitals in the chip font of every font set (lb_cap_14, the widest wins), plus 14 px
padding on each side, rounded up to 8 px (0.57.7 chipfit: 10 px, rounded up to 4, the rule of every row chip). Names of one width share a bucket; each bucket gets its own chip (outline +
label) and its own slide for the chips after it (the slot is 22 + w + 10, so the slide is w - 409). Conditions:
  FG_VerR_<w>  the names of that width, matched on ListItem.VideoVersionName (or the Curator sidecar's edition when the
               film has no version): one word = String.IsEqual; several words = the first word's start, the middle
               words, the last word's end (Kodi conditions break on spaces in a literal; an apostrophe ends the word)
  FG_VerB_<w>  that bucket and no wider one (a longer name that shares the words wins: no cut-off text)
  FG_VerKnown  any bucket; the 260 chip and its -149 slides stay for every other name (other languages, own names).
Run after rowsver_05653.py (and the other List row generators) and BEFORE chipfit: once chipfit has run, the undo
takes chipfit's own slides with it (2026-12-17: SDR on top of a 1080 chip). Never re-run it alone on a finished file."""
import io
import math
import os
import re
import sys

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rowsver_05653 as rv  # noqa: E402

SKIN = os.path.normpath(os.path.join(HERE, '..'))
P = os.path.join(SKIN, '1080i', 'Includes_Fused.xml')
MARK = '<!-- 0.57.7 verfit -->'
KNOWN = ' + !$EXP[FG_VerKnown]'
ADDONS = os.path.normpath(os.path.join(SKIN, '..'))
KODI_NAMES = ['Extended Edition', 'Unrated Version', 'Uncut Version', 'Remastered Version', 'Theatrical Cut',
              "Director's Cut", 'Special Edition', 'Limited Edition', 'Complete Edition', 'The Final Cut', 'Super Duper Cut',
              "Collector's Edition", "Ultimate Collector's Edition", 'Criterion Collection Edition', 'Fan Edit',
              'Black and White Edition', '10th Anniversary Edition', '20th Anniversary Edition', '25th Anniversary Edition',
              '30th Anniversary Edition', '40th Anniversary Edition', '50th Anniversary Edition']
# 0.58.12: quality names ("4K", "1080p DV/HDR": Metadata Updatarr names versions by quality when a film has no
# edition) are not measured here: qualver_05812.py hides them from the chip (run it after this script).
VOK = ('[!String.IsEmpty(ListItem.VideoVersionName) + !String.IsEqual(ListItem.VideoVersionName,$LOCALIZE[40400]) + '
       '!String.IsEqual(ListItem.VideoVersionName,NONE)]')
SOURCES = (('ListItem.VideoVersionName', VOK), ('Window(Home).Property(aeon.mi.edition)', '!' + VOK))
PAD, STEP, MAXW, BASE = 10, 4, 260, 409   # 0.57.7 chipfit: one rule for every chip of the rows (was 14 / 8)
MINW = 32


def font_files():
    """lb_cap_14 of every font set, where the file can be found here (special://home = the add-ons' parent)"""
    s = io.open(os.path.join(SKIN, '1080i', 'Font.xml'), encoding='utf-8').read()
    found, missing = [], []
    for m in re.finditer(r'<name>lb_cap_14</name><filename>([^<]*)</filename><size>(\d+)</size>', s):
        name, size = m.group(1), int(m.group(2))
        if name.startswith('special://home/addons/'):
            path = os.path.join(ADDONS, *name[len('special://home/addons/'):].split('/'))
        elif name == 'arial.ttf':
            path = 'C:/Windows/Fonts/arial.ttf'
        else:
            path = os.path.join(SKIN, 'fonts', name)
        (found if os.path.exists(path) else missing).append((path, size))
    return found, missing


FONTS, MISSING = font_files()
LOADED = [ImageFont.truetype(p, s) for p, s in FONTS]


def text_width(text):
    w = max(f.getlength(text.upper()) for f in LOADED)
    return w * 1.06 if MISSING else w           # a font set not on this PC: a little room for it


def fit_width(text, upper=False):
    """the chip rule of the Fused Glass rows: the text as drawn (capitals when the label is [UPPERCASE]), the widest
    font set, PAD px each side, rounded up to STEP, at least MINW"""
    t = text.upper() if upper else text
    w = max(f.getlength(t) for f in LOADED) * (1.06 if MISSING else 1)
    return max(MINW, int(math.ceil((w + 2 * PAD) / STEP) * STEP))


def chip_width(text):
    return fit_width(text, upper=True)


def match(src, text):
    """a condition true when src holds text (case is ignored by Kodi)"""
    words = text.split()
    if len(words) == 1 and "'" not in text:
        return 'String.IsEqual(%s,%s)' % (src, text)
    parts = ['String.StartsWith(%s,%s)' % (src, words[0].split("'")[0])]
    for w in words[1:-1]:
        parts.append('String.Contains(%s,%s)' % (src, w.split("'")[0]))
    if len(words) > 1:
        parts.append('String.EndsWith(%s,%s)' % (src, words[-1]))
    return '[%s]' % ' + '.join(parts)


def rules():
    """[(shown text, [(literal or words, kind)])]: what each name looks like in the chip and how it is matched"""
    shown = {}
    for key, pretty in rv.NAMES:
        shown.setdefault(pretty, set()).add(('key', key))
        shown[pretty].add(('text', pretty))
    for name in KODI_NAMES:
        shown.setdefault(name, set()).add(('text', name))
    return shown


def buckets():
    out = {}
    for text, how in rules().items():
        w = chip_width(text)
        if w > MAXW:
            continue                                    # the 260 chip as before
        conds = []
        for src, ok in SOURCES:
            alts = sorted(('String.IsEqual(%s,%s)' % (src, v)) if kind == 'key' else match(src, v) for kind, v in how)
            conds.append('[%s + [%s]]' % (ok, ' | '.join(alts)))
        out.setdefault(w, []).append((text, ' | '.join(conds)))
    return out


def expressions(bk):
    widths = sorted(bk, reverse=True)
    lines = []
    for w in widths:
        lines.append('\t<expression name="FG_VerR_%d">%s</expression>%s\n' % (w, ' | '.join('[%s]' % c for _, c in bk[w]), MARK))
    for n, w in enumerate(widths):
        wider = widths[:n]
        cond = '$EXP[FG_VerR_%d]' % w + (' + ![%s]' % ' | '.join('$EXP[FG_VerR_%d]' % x for x in wider) if wider else '')
        lines.append('\t<expression name="FG_VerB_%d">%s</expression>%s\n' % (w, cond, MARK))
    lines.append('\t<expression name="FG_VerKnown">%s</expression>%s\n' % (' | '.join('$EXP[FG_VerR_%d]' % w for w in widths), MARK))
    return ''.join(lines)


def undo(s):
    s = re.sub(r'\t<expression name="FG_Ver[RBK][^"]*">[^\n]*\n', '', s)
    s = re.sub(r'<control type="(?:image|label)">' + re.escape(MARK) + r'.*?</control>', '', s)
    s = re.sub(r'<animation [^>]*>Conditional</animation>' + re.escape(MARK), '', s)
    # chipfit moves slides into chip groups and back: find ours by their condition too, then drop stray marks
    s = re.sub(r'<animation [^>]*\$EXP\[FG_VerB_\d+\][^>]*>Conditional</animation>', '', s)
    return s.replace(MARK, '').replace(KNOWN, '')


CHIP = re.compile(r'(<control type="image"><left>22</left><top>49</top><width>260</width><height>26</height>.*?<visible>)([^<]*)'
                  r'(</visible></control>)(<control type="label"><left>30</left><top>49</top><width>244</width>.*?<visible>)([^<]*)'
                  r'(</visible></control>)')
SLIDE = re.compile(r'<animation effect="slide" start="0,0" end="-149,0" time="0" condition="([^"]*)">Conditional</animation>')


def layout(x, bk):
    def chips(m):
        img, lab = m.group(1) + m.group(2) + m.group(3), m.group(4) + m.group(5) + m.group(6)
        out = m.group(1) + m.group(2) + KNOWN + m.group(3) + m.group(4) + m.group(5) + KNOWN + m.group(6)
        for w in sorted(bk):
            vis = '%s + $EXP[FG_VerB_%d]' % (m.group(2), w)
            i2 = img.replace('<control type="image">', '<control type="image">' + MARK, 1).replace(
                '<width>260</width>', '<width>%d</width>' % w, 1).replace('<visible>%s</visible>' % m.group(2), '<visible>%s</visible>' % vis)
            l2 = lab.replace('<control type="label">', '<control type="label">' + MARK, 1).replace(
                '<width>244</width>', '<width>%d</width>' % (w - 16), 1).replace('<visible>%s</visible>' % m.group(5), '<visible>%s</visible>' % vis)
            out += i2 + l2
        return out

    x, n = CHIP.subn(chips, x)
    assert n == 1, ('chip', n)

    def slides(m):
        out = m.group(0).replace('" >', '">').replace('condition="%s"' % m.group(1), 'condition="%s%s"' % (m.group(1), KNOWN))
        for w in sorted(bk):
            out += ('<animation effect="slide" start="0,0" end="%d,0" time="0" condition="%s + $EXP[FG_VerB_%d]">Conditional</animation>%s'
                    % (w - BASE, m.group(1), w, MARK))
        return out

    x, n = SLIDE.subn(slides, x)
    assert n in (2, 3), ('slides', n)  # 2 once chipfit has wrapped the SDR chip in a group
    return x


def main():
    s = undo(io.open(P, encoding='utf-8').read())
    bk = buckets()
    j = s.index('<control type="fixedlist" id="510"')
    for tag in ('itemlayout', 'focusedlayout'):
        i = s.index('<%s' % tag, j)
        i = s.index('>', i) + 1
        e = s.index('</%s>' % tag, i)
        s = s[:i] + layout(s[i:e], bk) + s[e:]
    s = s.replace('</includes>', expressions(bk) + '</includes>', 1)
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    for w in sorted(bk):
        print('%3d  %s' % (w, ', '.join(t for t, _ in bk[w])))
    print('fonts measured: %d, not on this PC: %s' % (len(FONTS), [os.path.basename(p) for p, _ in MISSING]))


if __name__ == '__main__':
    main()
