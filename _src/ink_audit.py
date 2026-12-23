# -*- coding: utf-8 -*-
"""Ink audit (0.59.0, user 2026-12-22: "Fix the faults"): text that cannot be read on its own focus bar.

Kodi draws the labels of a SELECTED list item (the track or channel that plays, a ticked row) in <selectedcolor>, not
in <textcolor>. The skin's default selectedcolor is the normal light ink, so a focused row with dark ink on a white bar
turned white on white for exactly the playing item (Aeon's channel list over TV). Fused Glass's play queue passed the
light ink to the focused row through a <param>, which a search for colours in the row does not see.

So this expands every window as Kodi does (includes, params, conditions) once per look and works out, for each label of
a <focusedlayout> while its list has the focus (and of the <itemlayout>, for chips), the ground it stands on (the picture's own middle colour x diffuse, laid
over what is below) and the ink, normal and selected. PLAYING = readable, but not when the item plays / is ticked:
always a fault. With --all also 'focused' hits: too little contrast for some colour a condition could give, often a
combination that never happens, so look at the screen first.

Static: conditions on list items, players and properties are unknown, so every colour they could give is tried.
Usage: python _src/ink_audit.py [--all] [--look aeon|glass|fused|fused-frost|fused-outline|fgs] [window file ...]   exit code 1 with open hits"""
import copy
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.normpath(os.path.join(HERE, '..'))
X = os.path.join(SKIN, '1080i')
LIMIT = 2.0
LOOKS = {
    'aeon': (set(), {'aeon.menutheme': ''}),
    'glass': ({'aeon.vglass'}, {'aeon.menutheme': ''}),
    'fused': ({'aeon.vglass', 'aeon.fglass'}, {'aeon.fgmenu': '', 'aeon.fgfocus': ''}),
    'fused-frost': ({'aeon.vglass', 'aeon.fglass'}, {'aeon.fgmenu': '', 'aeon.fgfocus': 'frost'}),
    'fused-outline': ({'aeon.vglass', 'aeon.fglass'}, {'aeon.fgmenu': '', 'aeon.fgfocus': 'outline'}),
    'fgs': ({'aeon.vglass', 'aeon.fglass'}, {'aeon.fgmenu': 'system', 'aeon.menutheme': '', 'aeon.fgfocus': ''}),
}
COLOURS = {k: ['Fused Glass.xml'] if k[0] == 'f' else [] for k in LOOKS}   # Fused Glass brings its own colours file

INC, VAR, EXP, CONST, DEF, ROOTS = {}, {}, {}, {}, {}, {}


def load():
    for f in sorted(glob.glob(os.path.join(X, '*.xml'))):
        root = ET.parse(f).getroot()
        ROOTS[os.path.basename(f)] = root
        if root.tag != 'includes':
            continue
        for e in root:
            n = e.get('name')
            if e.tag == 'include' and n:
                INC.setdefault(n, e)
            elif e.tag == 'variable':
                VAR.setdefault(n, e)
            elif e.tag == 'expression':
                EXP.setdefault(n, (e.text or '').strip())
            elif e.tag == 'constant':
                CONST.setdefault(n, (e.text or '').strip())
            elif e.tag == 'default':
                DEF.setdefault(e.get('type'), e)


class Look:
    def __init__(self, name):
        self.name = name
        self.on, self.strings = LOOKS[name]
        self.colours = {}
        for f in ['defaults.xml'] + COLOURS[name]:
            p = os.path.join(SKIN, 'colors', f)
            if os.path.exists(p):
                for c in ET.parse(p).getroot().iter('color'):
                    self.colours[c.get('name')] = (c.text or '').strip()
        self.memo = {}

    # ---- conditions: True / False / None (unknown)
    def cond(self, text, focus=None):
        text = (text or '').strip()
        if not text:
            return True
        k = (text, focus)
        if k not in self.memo:
            self.memo[k] = None
            self.memo[k] = self._cond(text, focus)
        return self.memo[k]

    def _cond(self, text, focus):
        toks, i, depth, cur = [], 0, 0, ''
        while i < len(text):                       # split into atoms and [ ] ! + |
            c = text[i]
            if text.startswith('$EXP[', i):
                j = text.index(']', i)
                toks.append(('exp', text[i + 5:j]))
                i = j + 1
                continue
            if c in '[]!+|' and depth == 0:
                if cur.strip():
                    toks.append(('atom', cur.strip()))
                cur = ''
                toks.append((c, c))
            else:
                depth += (c == '(') - (c == ')')
                cur += c
            i += 1
        if cur.strip():
            toks.append(('atom', cur.strip()))
        pos = [0]

        def ors():
            v = ands()
            while pos[0] < len(toks) and toks[pos[0]][0] == '|':
                pos[0] += 1
                w = ands()
                v = True if (v is True or w is True) else (None if (v is None or w is None) else False)
            return v

        def ands():
            v = one()
            while pos[0] < len(toks) and toks[pos[0]][0] == '+':
                pos[0] += 1
                w = one()
                v = False if (v is False or w is False) else (None if (v is None or w is None) else True)
            return v

        def one():
            if pos[0] >= len(toks):
                return None
            t, s = toks[pos[0]]
            pos[0] += 1
            if t == '!':
                v = one()
                return None if v is None else not v
            if t == '[':
                v = ors()
                if pos[0] < len(toks) and toks[pos[0]][0] == ']':
                    pos[0] += 1
                return v
            if t == 'exp':
                return self.cond(EXP[s], focus) if s in EXP else None
            return self.atom(s, focus)
        return ors()

    def atom(self, s, focus):
        l = s.lower()
        if l in ('true', 'yes'):
            return True
        if l in ('false', 'no'):
            return False
        m = re.fullmatch(r'skin\.hassetting\(([^)]*)\)', l)
        if m:
            k = m.group(1).strip()
            return k in self.on if k in ('aeon.vglass', 'aeon.fglass') else None
        m = re.fullmatch(r'string\.isempty\(skin\.string\(([^)]*)\)\)', l) or re.fullmatch(r'skin\.string\(([^),]*)\)', l)
        if m and m.group(1).strip() in self.strings:
            empty = self.strings[m.group(1).strip()] == ''
            return empty if l.startswith('string.isempty') else not empty
        m = re.fullmatch(r'string\.isequal\(skin\.string\(([^)]*)\),([^)]*)\)', l) or re.fullmatch(r'skin\.string\(([^),]*),([^)]*)\)', l)
        if m and m.group(1).strip() in self.strings:
            return self.strings[m.group(1).strip()] == m.group(2).strip()
        m = re.fullmatch(r'control\.hasfocus\(([^)]*)\)', l)
        if m and focus is not None:
            return m.group(1).strip() == focus
        return None

    # ---- colours: every value a text can take
    def values(self, text, focus, seen=()):
        k = ('values', text, focus)
        if seen or k not in self.memo:
            got = self._values(text, focus, seen)
            if seen:
                return got
            self.memo[k] = got
        return self.memo[k]

    def _values(self, text, focus, seen):
        text = (text or '').strip()
        m = re.fullmatch(r'\$VAR\[([^\],]+)\]', text)
        if m:
            n = m.group(1)
            if n in seen or n not in VAR:
                return set()
            out = set()
            for v in VAR[n].findall('value'):
                c = self.cond(v.get('condition'), focus)
                if c is False:
                    continue
                out |= self.values(v.text, focus, seen + (n,))
                if c is True:
                    break
            return out
        if text.startswith('$'):
            return set()
        return {text} if text else set()

    def argb(self, name):
        s = self.colours.get(name, name)
        if s in self.colours and s != name:
            return self.argb(s)
        return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4, 6)) if re.fullmatch(r'[0-9a-fA-F]{8}', s) else None

    # ---- window expansion
    def expand(self, el, params, depth=0):
        out = []
        for c in el:
            if not isinstance(c.tag, str):
                continue
            if c.tag == 'include' and (c.get('content') or (c.text or '').strip()):
                if self.cond(sub(c.get('condition'), params)) is False or depth > 40:
                    continue
                n = sub(c.get('content') or c.text, params).strip()
                src = INC.get(n)
                if src is None:
                    continue
                p = {}
                for q in src.findall('param'):
                    p[q.get('name')] = q.get('value') if q.get('value') is not None else (q.text or '')
                for q in c.findall('param'):
                    p[q.get('name')] = sub(q.get('value') if q.get('value') is not None else (q.text or ''), params)
                body = src.find('definition')
                out += self.expand(body if body is not None else src, p, depth + 1)
            elif c.tag in ('param', 'definition') and el.tag == 'include':
                continue
            else:
                n = ET.Element(c.tag, {k: sub(v, params) for k, v in c.attrib.items()})
                n.text = sub(c.text, params)
                n.extend(self.expand(c, params, depth))
                out.append(n)
        return out


def sub(s, params):
    if not s or '$PARAM' not in s:
        return s
    return re.sub(r'\$PARAM\[([^\]]+)\]', lambda m: params.get(m.group(1)) or '', s)


@lru_cache(None)
def middle(tex):
    """the picture's middle colour (r, g, b, a), None when it is not one of the skin's pictures"""
    from PIL import Image
    p = os.path.join(SKIN, 'media', tex)
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGBA')
    return im.getpixel((im.width // 2, im.height // 2))


def num(el, tag, ref=0):
    t = (el.findtext(tag) or '').strip()
    t = CONST.get(t, t)
    return int(float(t)) if re.fullmatch(r'-?\d+(\.\d+)?', t) else None


def lum(rgb):
    v = [(c / 255 / 12.92) if c / 255 <= .03928 else ((c / 255 + .055) / 1.055) ** 2.4 for c in rgb]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def over(top, a, below):
    return tuple(top[i] * a + below[i] * (1 - a) for i in range(3))


def spread(cols, most=8):
    """the darkest, the lightest and some between: stacked layers with unknown conditions would double the set each time"""
    if len(cols) <= most:
        return cols
    s = sorted(cols, key=lambda c: (lum(c), c))
    return {s[round(i * (len(s) - 1) / (most - 1))] for i in range(most)}


def rows(look, layout, focus, lw, lh):
    """(label element, ground colours) for every label drawn in the focused row"""
    grounds = [((0, 0, lw, lh), {(20, 20, 22)})]
    found = []

    def walk(el, ox, oy, pw, ph, sure):
        for c in el:
            if c.tag != 'control':
                continue
            state = sure
            for v in c.findall('visible'):
                r = look.cond(v.text, focus)
                if r is False:
                    state = False
                elif r is None and state is True:
                    state = None
            if state is False:
                continue
            l, t, w, h, r, b = (num(c, k) for k in ('left', 'top', 'width', 'height', 'right', 'bottom'))
            w = w if w is not None else max(0, pw - (l or 0) - (r or 0))
            h = h if h is not None else max(0, ph - (t or 0) - (b or 0))
            l = l if l is not None else (pw - r - w if r is not None else 0)
            t = t if t is not None else (ph - b - h if b is not None else 0)
            x, y = ox + l, oy + t
            kind = c.get('type')
            if kind in ('group', 'grouplist'):
                walk(c, x, y, w, h, state)
            elif kind == 'image':
                e = c.find('texture')
                if e is None:
                    continue
                cols = look.values(e.get('colordiffuse') or 'ffffffff', focus)
                below, got = at(x + w / 2, y + h / 2), set()     # every colour / picture it could have counts, not the last one
                for tex in sorted(look.values(e.text, focus)):
                    mid = middle(tex)
                    if mid is None or mid[3] == 0:
                        continue
                    for col in sorted(cols):
                        q = look.argb(col)
                        if q is None:
                            continue
                        a = q[0] / 255 * mid[3] / 255
                        rgb = tuple(mid[i] * q[i + 1] / 255 for i in range(3))
                        if a < .08:
                            continue
                        got |= {over(rgb, a, g) for g in below}
                if got:
                    grounds.append(((x, y, w, h), spread(got | (below if state is None else set()))))
            elif kind in ('label', 'textbox'):
                found.append((c, at(x + min(w, 40) / 2, y + h / 2)))

    def at(px, py):
        got = {(20, 20, 22)}
        for (x, y, w, h), g in grounds:
            if x <= px <= x + w and y <= py <= y + h:
                got = g
        return got
    walk(layout, 0, 0, lw, lh, True)
    return found


def audit(look, name):
    root = ET.Element('window')
    root.extend(look.expand(ROOTS[name], {}))
    for lst in root.iter('control'):
        if lst.get('type') not in ('list', 'fixedlist', 'wraplist', 'panel'):
            continue
        lid = lst.get('id') or '?'
        for lay in lst.findall('focusedlayout') + lst.findall('itemlayout'):
            foc = lid if lay.tag == 'focusedlayout' else None      # a chip in a row without the focus counts too
            if look.cond(lay.get('condition')) is False:
                continue
            w = lay.get('width') or lst.findtext('width') or '0'
            h = lay.get('height') or lst.findtext('height') or '0'
            w, h = (CONST.get(v, v) for v in (w, h))
            w, h = (int(v) if v.isdigit() else 1000 for v in (w, h))
            for lab, ground in rows(look, lay, foc, w, h):
                default = DEF.get('label')

                def worst(tag):
                    c = lab.findtext(tag)
                    got = []
                    for ink in sorted(look.values(default.findtext(tag) if c is None else c, foc)):
                        q = look.argb(ink)
                        if q is not None and q[0] >= 40:
                            got.append((round(min(contrast(over(q[1:], q[0] / 255, g), g) for g in ground), 2), ink))
                    return min(got) if got else (99, '')
                def best(tag, g):
                    c = lab.findtext(tag)
                    got = [(contrast(over(q[1:], q[0] / 255, g), g), ink) for ink in look.values(default.findtext(tag) if c is None else c, foc)
                           for q in [look.argb(ink)] if q is not None and q[0] >= 40]
                    return max(got) if got else (99, '')
                plain, sel = worst('textcolor'), worst('selectedcolor')
                text = (lab.findtext('label') or '').strip()[:60]
                # on one of the colours the bar can have, no ink a playing item can get is readable, while the normal ink is
                none = [(s, p) for s, p in ((best('selectedcolor', g), best('textcolor', g)) for g in sorted(ground)) if s[0] < LIMIT <= p[0]]
                if none:
                    s, p = min(none)
                    yield 'PLAYING', name, lid, s[1], round(s[0], 2), '%s   (else %s %s)' % (text, p[1], round(p[0], 2))
                    continue
                if sel[0] < LIMIT and sel[0] < plain[0] * .7:
                    yield 'PLAYING', name, lid, sel[1], sel[0], '%s   (else %s %s)' % (text, plain[1], plain[0])
                elif plain[0] < LIMIT and foc:
                    yield 'focused', name, lid, plain[1], plain[0], text


def job(a):
    if not ROOTS:
        load()
    look = LOOKED.setdefault(a[0], Look(a[0]))
    return a[0], sorted(set(audit(look, a[1])))


LOOKED = {}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    args = sys.argv[1:]
    looks = [args[args.index('--look') + 1]] if '--look' in args else list(LOOKS)
    load()
    files = [a for a in args if a.endswith('.xml')] or [n for n, r in ROOTS.items() if r.tag == 'window']
    files.sort(key=lambda n: n not in ('SkinSettings.xml', 'MyVideoNav.xml', 'Home.xml', 'MyMusicNav.xml'))
    from concurrent.futures import ProcessPoolExecutor
    total = maybe = 0
    with ProcessPoolExecutor(6) as ex:
        got = list(ex.map(job, [(l, f) for f in files for l in looks]))
    for ln, hits in sorted(got):
        for h in hits:
            if h[0] == 'PLAYING':
                total += 1
            else:
                maybe += 1
            if h[0] == 'PLAYING' or '--all' in args:
                print('%-5s %-7s %-32s list %-6s %-14s %-5s %s' % ((ln,) + h))
    print('--', total or 'no open hits', '| to look at with --all (conditions unknown here):', maybe)
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
