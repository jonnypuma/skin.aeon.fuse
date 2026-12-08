# -*- coding: utf-8 -*-
"""0.57.7 every chip of the Fused Glass rows fits its text (List 510, Low list 527, Episode combined 538). The user,
2026-12-08, after the version and audio chips: "DV is also pretty wide, same with R certification chip ... would be
nice if chips could be better fitted to the number of characters in them".

A Kodi list row cannot measure a text or count its characters, so every text a chip can show is measured here, in the
chip font of every font set (lb_cap_14, the widest wins), as it is drawn, and gets a chip of its width. One rule for
every chip (verfit_0577.fit_width): the text, 10 px each side, rounded up to 4, at least 32.
  resolution  $VAR[Aeon_ResChip]: 8K 4K 1080 720 SD
  HDR         $VAR[FG_L_HdrChip]: DV with its profile (DV P5, DV P7 FEL, DV P8.1 ...), DV, HDR10+, HDR10, HLG; one chip
              per text with the text written in (the profile comes from a Home property after the row is drawn, and
              Kodi only re-reads a row's labels when the row is laid out again, so a $VAR label showed "DV" in the
              profile's wide chip); hdrw_0571's four sizes are folded back into one first. SDR: its own chip.
  audio       $VAR[FG_EcAudio]: the codec table of audfit_0577.py (FG_AuB_<w>)
  aspect      $INFO[ListItem.VideoAspect]:1: Kodi's 13 aspect names 1.00 ... 2.76
  certificate $VAR[Aeon_Cert]: its 51 texts (NC-17 ... R ... NR)
For the resolution, aspect and certificate chips the texts of one width share a chip; where two texts' conditions can
both hold (Aeon_Cert's 18 also matches 18A), the wider chip wins: never cut text. Anything the tables do not know
keeps the old chip (!$EXP[FG_Cf<kind>Known]). Every chip after one in the row moves by the difference.
How (v5, after box timings 2026-12-08: a label copy per width made each Down 0.3 s, outline copies 0.18 s, before
any fitting 0.12 s): each chip (outline + label) sits in a group of its own (comment ' 0.57.7 chipfit chip L W'
keeps the label's old left / width for the undo) that carries the slides outline and label share. ONE label per chip,
as wide as the widest text, centred by slides. Resolution, audio, aspect, certificate: ONE outline picking a drawn
picture of the right width (media/fg/chipfit/e8_<canvas>x<h>_w<w>.png = fg/e8.png 9-sliced as Kodi draws it, via
$VAR FG_CfTex_*; read when the row is laid out, like the label). HDR keeps an outline copy per width (its DV profile
is a Home property that comes later; a $VAR would stay stale). Slides add up: every move / centring is one slide by
the smallest offset (condition Known) plus one per binary digit of the rest (FG_Cf<kind>Bit<C|M><base>_<px>).
Run after hdrw_0571.py and verfit_0577.py (replaces audfit_0577.py's own pass). Repeatable: takes out its own (and
audfit's) controls, slides, conditions and expressions first."""
import io
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audfit_0577 as af  # noqa: E402
import hdrw_0571 as h  # noqa: E402
import verfit_0577 as vf  # noqa: E402

F = h.F
X = os.path.dirname(F)
MARK = ' 0.57.7 chipfit '
# speed (box, 2026-12-08): an outline copy per width made every row 3x heavier to build (each Down 0.12 -> 0.18 s).
# For texts that come with the item (not the DV profile, a Home property that arrives later) one outline image per
# chip picks a drawn picture of the right width instead: a $VAR texture is read when the row is laid out, like the
# label next to it, so it needs no copies and no test per frame.
TEX = ('Res', 'Au', 'Asp', 'Cert')
MEDIA = os.path.join(os.path.dirname(os.path.dirname(h.F)), 'media')
PNG = 'fg/chipfit/e8_%dx%d_w%d.png'     # canvas width x height, the outline drawn w wide from the left
TEXVARS = {}
# and slides add up: a chip's move (or its label's centring) is one slide by the smallest offset on any known text
# plus one slide per binary digit of the rest, about 6 slides for the 19 audio widths instead of 18
BITS = {}
LISTS = ('510', '527', '538')
ASPECTS = ('1.00', '1.19', '1.33', '1.37', '1.66', '1.78', '1.85', '2.00', '2.20', '2.35', '2.40', '2.55', '2.76')
PROFILES = ('P4', 'P5', 'P7', 'P7 FEL', 'P7 MEL', 'P8', 'P8.1', 'P8.2', 'P8.4', 'P9', 'P10', 'P10.1', 'P10.2', 'P10.4')
DVP = 'Window(Home).Property(aeon.dvp)'
SIGNS = {'$VAR[Aeon_ResChip]': 'Res', '$VAR[FG_L_HdrChip]': 'Hdr', 'SDR': 'Sdr', '$VAR[FG_EcAudio]': 'Au',
         '$INFO[ListItem.VideoAspect]:1': 'Asp', '$VAR[Aeon_Cert]': 'Cert'}


def variable(name):
    """[(condition, text)] of a skin variable"""
    for f in sorted(os.listdir(X)):
        if f.endswith('.xml'):
            s = io.open(os.path.join(X, f), encoding='utf-8').read()
            m = re.search(r'<variable name="%s">(.*?)</variable>' % re.escape(name), s, re.S)
            if m:
                return re.findall(r'<value(?: condition="([^"]*)")?>([^<]*)</value>', m.group(1))
    raise SystemExit('no variable ' + name)


def widest_wins(kind, texts):
    """texts [(condition, text)] -> {'units': [(width, expression)], 'exps', 'report'}: one outline per width, the
    wider one where two can hold"""
    by_w = {}
    for cond, text in texts:
        by_w.setdefault(vf.fit_width(text), []).append((cond, text))
    widths = sorted(by_w, reverse=True)
    exps, units = [], []
    for w in widths:
        exps.append(('FG_Cf%sR_%d' % (kind, w), ' | '.join('[%s]' % c for c, _ in by_w[w])))
    for n, w in enumerate(widths):
        wider = widths[:n]
        exps.append(('FG_Cf%sB_%d' % (kind, w), '$EXP[FG_Cf%sR_%d]' % (kind, w) +
                     (' + ![%s]' % ' | '.join('$EXP[FG_Cf%sR_%d]' % (kind, x) for x in wider) if wider else '')))
        units.append((w, 'FG_Cf%sB_%d' % (kind, w)))
    exps.append(('FG_Cf%sKnown' % kind, ' | '.join('$EXP[FG_Cf%sR_%d]' % (kind, w) for w in widths)))
    return {'units': sorted(units), 'exps': exps, 'report': dict((w, [t for _, t in by_w[w]]) for w in widths),
            'known': 'FG_Cf%sKnown' % kind}


def hdr_units():
    """the HDR texts with exclusive conditions (the cascade of FG_L_HdrChip); one outline per width; the Dolby Vision
    profiles get labels of their own with the text written in (the profile is a Home property that arrives after
    the row is drawn: a $VAR label keeps the text it had then)"""
    dvt, prof = h.DVT, h.PROF
    texts = []
    for p in PROFILES:
        if ' ' in p:
            a, b = p.split(' ')
            match = '[String.StartsWith(%s,%s) + String.EndsWith(%s,%s)]' % (DVP, a, DVP, b)
        else:
            match = 'String.IsEqual(%s,%s)' % (DVP, p)
        texts.append(('[%s + %s + %s]' % (dvt, prof, match), 'DV ' + p, True))
    texts += [('[%s + ![%s]]' % (dvt, prof), 'DV', False),
              ('String.IsEqual(ListItem.HdrType,hdr10plus)', 'HDR10+', False),
              ('[String.IsEqual(ListItem.HdrType,hdr10) | String.IsEqual(ListItem.HdrType,hdr)]', 'HDR10', False),
              ('String.IsEqual(ListItem.HdrType,hlg)', 'HLG', False)]
    exps, by_w, literal, report = [], {}, [], {}
    for n, (cond, text, lit) in enumerate(texts):
        w = vf.fit_width(text)
        exps.append(('FG_CfHdrT_%d' % n, cond))
        by_w.setdefault(w, []).append(n)
        report.setdefault(w, []).append(text)
        if lit:
            literal.append((w, 'FG_CfHdrT_%d' % n, text))
    units = []
    for w in sorted(by_w):
        exps.append(('FG_CfHdrW_%d' % w, ' | '.join('$EXP[FG_CfHdrT_%d]' % n for n in by_w[w])))
        units.append((w, 'FG_CfHdrW_%d' % w))
    exps.append(('FG_CfHdrKnown', ' | '.join('$EXP[FG_CfHdrW_%d]' % w for w in sorted(by_w))))
    exps.append(('FG_CfHdrLit', ' | '.join('$EXP[%s]' % e for _, e, _ in literal)))
    return {'units': units, 'exps': exps, 'report': report, 'known': 'FG_CfHdrKnown', 'literal': literal,
            'lit_any': 'FG_CfHdrLit'}


def audio_units():
    bk, texts = af.buckets()
    exps = re.findall(r'<expression name="([^"]+)">([^<]*)</expression>', af.expressions(bk))
    return {'units': [(w, 'FG_AuB_%d' % w) for w in sorted(bk)], 'exps': exps, 'known': 'FG_AuKnown',
            'report': dict((w, sorted(set(t))) for w, t in texts.items())}


def kinds():
    res = widest_wins('Res', variable('Aeon_ResChip'))
    asp = widest_wins('Asp', [('String.IsEqual(ListItem.VideoAspect,%s)' % a, a + ':1') for a in ASPECTS])
    cert = widest_wins('Cert', [(c, t) for c, t in variable('Aeon_Cert') if c])
    return {'Res': res, 'Hdr': hdr_units(), 'Au': audio_units(), 'Asp': asp, 'Cert': cert}


# ---------------------------------------------------------------- the rows
CHIP = ' 0.57.7 chipfit chip %d %d '        # the group round one chip; the label's own left and width


def is_copy(c):
    return any(k.tag is ET.Comment and (k.text in (MARK, af.MARK)) for k in c)


def chip_mark(c):
    m = next((k.text for k in c if k.tag is ET.Comment and (k.text or '').startswith(' 0.57.7 chipfit chip ')), None)
    return tuple(int(x) for x in m.split()[3:5]) if m else None


def trailing(parent, a):
    """the comment right after an animation (a generator's mark), or None"""
    kids = list(parent)
    i = kids.index(a) + 1
    return kids[i] if i < len(kids) and kids[i].tag is ET.Comment else None


def ours(cond):
    return 'FG_Cf' in cond or 'FG_AuB_' in cond


def undo_tree(e):
    """take out the copies, slides and conditions of chipfit (and audfit), then open the chip groups again"""
    for box, _ in h.containers(e, out=[]):
        for c in list(box):
            if c.tag == 'control' and is_copy(c):
                box.remove(c)
        for c in box.findall('control'):
            for a in c.findall('animation'):
                if ours(a.get('condition', '')):
                    c.remove(a)
            for v in c.findall('visible'):
                if (v.text or '').startswith('!$EXP[FG_Cf') or v.text == '!$EXP[FG_AuKnown]':
                    c.remove(v)
    for box, _ in h.containers(e, out=[]):
        for g in list(box.findall('control')):
            mark = chip_mark(g)
            if not mark:
                continue
            kids = g.findall('control')
            lab = next(k for k in kids if k.get('type') == 'label')
            lab.find('left').text, lab.find('width').text = str(mark[0]), str(mark[1])
            lifted = [(a, trailing(g, a)) for a in g.findall('animation')]
            at = list(box).index(g)
            box.remove(g)
            for k in kids:
                for a, note in lifted:
                    a.tail = None
                    k.append(h.parse(ET.tostring(a, encoding='unicode')))
                    if note is not None:
                        k.append(ET.Comment(note.text))
                box.insert(at, k)
                at += 1


def fold_hdrw(e):
    """hdrw_0571's four HDR chips (100 / 80 / 72 / 52, the classes in their first <visible>) back to one, its slides out"""
    c100, rest = h.CLASSES[0][1], [c for _, c in h.CLASSES[1:]]
    for box, _ in h.containers(e, out=[]):
        for k in list(box.findall('control')):
            texts = [v.text or '' for v in k.findall('visible')]
            first = texts[0] if texts else ''
            if any(first == c or first.endswith('] + ' + c) for c in rest) and k.get('type') in ('image', 'label'):
                box.remove(k)
                continue
            if first == c100 or first.endswith('] + ' + c100):
                v = k.find('visible')
                v.text = first[1:-len('] + ' + c100)] if first != c100 else ''
                if not v.text:
                    k.remove(v)
            for a in k.findall('animation'):
                cond = a.get('condition', '')
                if any(cond == c or cond.endswith('] + ' + c) for c in rest):
                    k.remove(a)


def chips(box):
    """the chips of a box: [(kind, image, label, inset)] in row order"""
    kids = [k for k in box if k.tag == 'control']
    out = []
    for lab in kids:
        kind = SIGNS.get(lab.findtext('label') or '') if lab.get('type') == 'label' else None
        if not kind:
            continue
        y, lx, lw = h.num(lab, 'top'), h.num(lab, 'left'), h.num(lab, 'width')
        img = next((i for i in kids if i.get('type') == 'image' and (i.findtext('texture') or '') == 'fg/e8.png'
                    and h.num(i, 'top') == y and 0 <= lx - h.num(i, 'left') <= 18
                    and h.num(i, 'width') == lw + 2 * (lx - h.num(i, 'left'))), None)
        if img is None:
            raise SystemExit('no chip outline for %s at %d,%d' % (kind, lx, y))
        out.append((kind, img, lab, lx - h.num(img, 'left')))
    return sorted(out, key=lambda c: h.num(c[1], 'left'))


def vis_of(c):
    return ' + '.join('[%s]' % v.text for v in c.findall('visible') if v.text)


def boxes(e):
    """[(group, x, y, chain)]: every container of a layout with its offset and the groups from the layout down to it"""
    out = []

    def walk(g, x, y, chain):
        out.append((g, x, y, chain))
        for c in g.findall('control'):
            if c.get('type') == 'group' and not chip_mark(c):
                walk(c, x + h.num(c, 'left'), y + h.num(c, 'top'), chain + [c])
    walk(e, 0, 0, [e])
    return out


def wrap(box, img, lab, inset):
    """one group round the chip (outline + label): the slides both carry move to it, so a chip's moves are tested
    once, whatever is added inside"""
    g = ET.Element('control', {'type': 'group'})
    g.append(ET.Comment(CHIP % (h.num(lab, 'left'), h.num(lab, 'width'))))
    for a in img.findall('animation') + lab.findall('animation'):
        a.tail = None
    lab_anims = [ET.tostring(a, encoding='unicode') for a in lab.findall('animation')]
    for a in img.findall('animation'):
        x = ET.tostring(a, encoding='unicode')
        if x in lab_anims:
            g.append(h.parse(x))
            note = trailing(img, a)
            if note is not None:  # verfit's mark after its slides goes along, or verfit cannot find them again
                g.append(ET.Comment(note.text))
                img.remove(note)
            img.remove(a)
            la = lab.findall('animation')[lab_anims.index(x)]
            note = trailing(lab, la)
            if note is not None:
                lab.remove(note)
            lab.remove(la)
            lab_anims.remove(x)
    at = list(box).index(img)
    box.remove(img)
    box.remove(lab)
    g.append(img)
    g.append(lab)
    box.insert(at, g)
    return g


def targets(conts, chain, ax, ay, skip):
    """what comes after a chip on its line (further right) in its own group and the groups around it: [(control,
    condition of the groups between)]. Groups beside it (other variants of the row) are left alone."""
    out = []
    for g, x, y, ch in conts:
        if g not in chain:
            continue
        between = chain[chain.index(g) + 1:]
        cond = ' + '.join(vis_of(b) for b in between if vis_of(b))
        for k in g.findall('control'):
            if k in skip:
                continue
            if chip_mark(k):
                kx, ky = h.num(k.find('control'), 'left'), h.num(k.find('control'), 'top')
            elif k.get('type') in ('image', 'label'):
                kx, ky = h.num(k, 'left'), h.num(k, 'top')
            else:
                continue
            if y + ky == ay and x + kx > ax:
                out.append((k, cond))
    return out


OUTSIDE = {}


def slide_once(k, dx, cond):
    for a in k.findall('animation'):
        if a.get('condition') == cond and a.get('end') == '%d,0' % dx:
            return
    a = ET.Element('animation', {'effect': 'slide', 'start': '0,0', 'end': '%d,0' % dx, 'time': '0', 'condition': cond})
    a.text = 'Conditional'
    at = max([i for i, c in enumerate(k) if c.tag == 'animation'] or [len([c for c in k if c.tag is ET.Comment]) - 1]) + 1
    k.insert(at, a)


def bit_slides(kind, base, units, known, half):
    """[(dx, condition)] that add up to w - base (half: (w - base) // 2) for whichever unit holds, nothing when none"""
    offs = [(((w - base) // 2) if half else (w - base), exp) for w, exp in units]
    r = min(o for o, _ in offs)
    xs = [(o - r, exp) for o, exp in offs]
    g = 0
    for x, _ in xs:
        g = math.gcd(g, x)
    out = [(r, '$EXP[%s]' % known)] if r else []
    if g:
        for i in range((max(x for x, _ in xs) // g).bit_length()):
            members = [exp for x, exp in xs if (x // g) >> i & 1]
            if members:
                name = 'FG_Cf%sBit%s%d_%d' % (kind, 'C' if half else 'M', base, g << i)
                cond = ' | '.join('$EXP[%s]' % e for e in members)
                assert BITS.setdefault(name, cond) == cond, name
                out.append((g << i, '$EXP[%s]' % name))
    return out


def fit_sdr(img, lab, log):
    """SDR: one text; hdrw made it 52 (its -48 slides on the chips after it stay right while the width is 52)"""
    w = vf.fit_width('SDR')
    assert w == 52, 'SDR is %d now: the -48 slides of hdrw_0571 need the new width' % w
    img.find('width').text = str(w)
    lab.find('width').text = str(w - 2 * (h.num(lab, 'left') - h.num(img, 'left')))
    log.append('    SDR %d' % w)


def fit(g, kind, img, lab, inset, k, nxt, log):
    """outlines per width in the chip group; the one label centred on the outline shown (slides of half the
    difference); the chips after it move by the difference"""
    base = h.num(img, 'width')
    vis = vis_of(img)
    units = k['units']
    widest = max([w for w, _ in units] + [base])
    ET.SubElement(img, 'visible').text = '!$EXP[%s]' % k['known']
    at = list(g).index(img) + 1
    if kind in TEX:
        canvas, hgt, tx = max(w for w, _ in units), h.num(img, 'height'), img.find('texture')
        assert tx.text == 'fg/e8.png' and tx.get('border') == '8', (kind, tx.attrib, tx.text)
        name = 'FG_CfTex_%s_%d_%d' % (kind, canvas, hgt)
        vals = [(exp, PNG % (canvas, hgt, w)) for w, exp in units]
        assert TEXVARS.setdefault(name, vals) == vals, name
        c = h.parse(ET.tostring(img, encoding='unicode'))
        c.remove(c.findall('visible')[-1])
        c.insert(0, ET.Comment(MARK))
        c.find('width').text = str(canvas)
        t = c.find('texture')
        del t.attrib['border']
        t.text = '$VAR[%s]' % name
        v = ET.Element('visible')
        v.text = '$EXP[%s]' % k['known']
        c.insert(list(c).index(c.find('visible')) if c.find('visible') is not None else len(c), v)
        g.insert(at, c)
        drawn = ()
    else:
        drawn = units
    for w, exp in drawn:
        c = h.parse(ET.tostring(img, encoding='unicode'))
        c.remove(c.findall('visible')[-1])
        c.insert(0, ET.Comment(MARK))
        c.find('width').text = str(w)
        v = ET.Element('visible')
        v.text = '$EXP[%s]' % exp  # first: Kodi joins the visibles in order and stops at the first false one
        c.insert(list(c).index(c.find('visible')) if c.find('visible') is not None else len(c), v)
        g.insert(at, c)
        at += 1
    # the label: wide enough for the widest text, centred where the old chip's centre was, then half the difference
    lab.find('width').text = str(widest - 2 * inset)
    lab.find('left').text = str(h.num(img, 'left') + inset - (widest - base) // 2)
    for dx, cond in bit_slides(kind, base, units, k['known'], True):
        slide_once(lab, dx, cond)
    for w, exp, text in k.get('literal', ()):
        c = h.parse(ET.tostring(lab, encoding='unicode'))
        for a in c.findall('animation'):
            if ours(a.get('condition', '')):
                c.remove(a)
        c.insert(0, ET.Comment(MARK))
        c.find('left').text = str(h.num(img, 'left') + inset)
        c.find('width').text = str(w - 2 * inset)
        c.find('label').text = text
        ET.SubElement(c, 'visible').text = '$EXP[%s]' % exp
        g.append(c)
    if k.get('lit_any'):
        ET.SubElement(lab, 'visible').text = '!$EXP[%s]' % k['lit_any']
    moves = bit_slides(kind, base, units, k['known'], False)
    for t, around in nxt:
        for dx, exp in moves:
            # the width test first (false on most rows, so the rest is skipped). A control outside the chip's
            # group (the SDR chip sits at the row's root) gets the same slide from every row variant: leave the
            # variants' long conditions out and let slide_once keep one, as long as the variants agree
            cond = ' + '.join(x for x in (exp, vis) if x)
            if around:
                OUTSIDE.setdefault(id(t), {}).setdefault(exp, set()).add((dx, cond))
            slide_once(t, dx, cond)
    log.append('    %-4s x %4d base %3d inset %d: %d outlines, %d labels, %d after (%d outside its group)'
               % (kind, h.num(img, 'left'), base, inset, len(units), 1 + len(k.get('literal', ())), len(nxt),
                  sum(1 for _, a in nxt if a)))


def outline(canvas, hgt, w, b=8):
    """fg/e8.png drawn the way Kodi draws it with border="8" at w x hgt (corners as they are, edges and middle
    stretched), from the left of a transparent canvas x hgt"""
    from PIL import Image
    src = Image.open(os.path.join(MEDIA, 'fg', 'e8.png')).convert('RGBA')
    sw, sh = src.size
    out = Image.new('RGBA', (canvas, hgt), (0, 0, 0, 0))
    cols = [(0, b, 0, b), (b, sw - b, b, w - b), (sw - b, sw, w - b, w)]
    rows = [(0, b, 0, b), (b, sh - b, b, hgt - b), (sh - b, sh, hgt - b, hgt)]
    for sx0, sx1, dx0, dx1 in cols:
        for sy0, sy1, dy0, dy1 in rows:
            if dx1 > dx0 and dy1 > dy0:
                p = src.crop((sx0, sy0, sx1, sy1))
                if p.size != (dx1 - dx0, dy1 - dy0):
                    p = p.resize((dx1 - dx0, dy1 - dy0), Image.BILINEAR)
                out.paste(p, (dx0, dy0))
    return out


def pictures():
    """the outlines the $VAR textures name, written fresh; old ones in the folder go"""
    want = {}
    for vals in TEXVARS.values():
        for _, path in vals:
            want[os.path.normpath(os.path.join(MEDIA, path))] = path
    folder = os.path.join(MEDIA, 'fg', 'chipfit')
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        if os.path.normpath(os.path.join(folder, f)) not in want:
            os.remove(os.path.join(folder, f))
    for full, path in want.items():
        canvas, hgt, w = (int(x) for x in re.match(r'.*e8_(\d+)x(\d+)_w(\d+)\.png$', path).groups())
        outline(canvas, hgt, w).save(full, optimize=True)


def main():
    s = io.open(F, encoding='utf-8').read()
    s = re.sub(r'\t<expression name="FG_(?:Cf|Au[PXBK])[^"]*">[^\n]*\n', '', s)
    s = re.sub(r'\t<variable name="FG_CfTex_[^"]*">[^\n]*\n', '', s)
    TEXVARS.clear()
    BITS.clear()
    ks = kinds()
    log = []
    for cid in LISTS:
        a = re.search(r'<control type="(?:list|fixedlist|panel)" id="%s">' % cid, s).start()
        b = h.span(s, a)
        t = s[a:b]
        out, pos = '', 0
        for m in re.finditer(r'<(itemlayout|focusedlayout)\b[^>]*>.*?</\1>', t, re.S):
            e = h.parse(m.group(0))
            undo_tree(e)
            fold_hdrw(e)
            log.append('%s %s' % (cid, m.group(1)))
            conts = boxes(e)
            found = []
            for g, x, y, chain in conts:
                for kind, img, lab, inset in chips(g):
                    found.append([x + h.num(img, 'left'), y + h.num(img, 'top'), kind, g, img, lab, inset, chain])
            found.sort(key=lambda c: c[0])
            for f in found:
                f.append(wrap(f[3], f[4], f[5], f[6]))
            for ax, ay, kind, box, img, lab, inset, chain, grp in found:
                if kind == 'Sdr':
                    fit_sdr(img, lab, log)
                else:
                    fit(grp, kind, img, lab, inset, ks[kind], targets(conts, chain, ax, ay, {grp}), log)
            for per in OUTSIDE.values():
                for exp, got in per.items():
                    assert len(got) == 1, ('row variants slide a control outside them differently', exp, got)
            OUTSIDE.clear()
            out += t[pos:m.start()] + ET.tostring(e, encoding='unicode')
            pos = m.end()
        s = s[:a] + out + t[pos:] + s[b:]
    exps = ''.join('\t<expression name="%s">%s</expression><!--%s-->\n' % (n, v, MARK) for k in ks.values() for n, v in k['exps'])
    exps += ''.join('\t<expression name="%s">%s</expression><!--%s-->\n' % (n, v, MARK) for n, v in sorted(BITS.items()))
    exps += ''.join('\t<variable name="%s">%s</variable><!--%s-->\n'
                    % (n, ''.join('<value condition="$EXP[%s]">%s</value>' % v for v in vals), MARK)
                    for n, vals in sorted(TEXVARS.items()))
    s = s.replace('</includes>', exps + '</includes>', 1)
    pictures()
    io.open(F, 'w', encoding='utf-8', newline='').write(s)
    for line in log:
        print(line)
    for kind, k in ks.items():
        print(kind)
        for w in sorted(k['report']):
            print('  %3d  %s' % (w, ', '.join(k['report'][w])))


if __name__ == '__main__':
    main()
