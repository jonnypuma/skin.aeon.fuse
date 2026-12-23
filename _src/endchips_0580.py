# -*- coding: utf-8 -*-
"""0.58.0 List view: the chips of the list's last rows at once (helper 0.3.144, user 2026-12-09).

Kodi fills a library list from the top (about 7.5 ms a film from MySQL): after Up from the first of 6,129 films the
last rows had no resolution / HDR / audio / aspect for 46 s. The helper (resources/lib/endchips.py, endpreload.py)
reads those rows' stream details from the library and publishes, per chip test, a Home property listing the rows'
paths. This generator rewrites every chip test the Fused Glass List view (fixedlist 510) reaches, in the view and in
every $VAR / $EXP it uses, so a row whose own field is still empty asks the helper's list:

  String.IsEmpty(ListItem.F)   -> [String.IsEmpty(ListItem.F) + !String.Contains(<aeon.tail.f>,ListItem.FileNameAndPath)]
  !String.IsEmpty(ListItem.F)  -> [!String.IsEmpty(ListItem.F) | String.Contains(<aeon.tail.f>,ListItem.FileNameAndPath)]
  OP(ListItem.F,v)             -> [OP(ListItem.F,v) | [String.IsEmpty(ListItem.F) + String.Contains(<aeon.tail.f.op.v>,...)]]
  !OP(ListItem.F,v)            -> [!OP(ListItem.F,v) + [!String.IsEmpty(ListItem.F) | !String.Contains(<aeon.tail.f.op.v>,...)]]
  $INFO[ListItem.VideoAspect]  -> $VAR[EP_VideoAspect] (Kodi's 16 aspect names)

String.Contains with a plain infolabel as its second parameter is read per row in Kodi 22; $INFO inside a property
name is not (tested on the box 2026-12-09, mockups/end-preload). A loaded row stops at its own field, so the extra
test only runs for rows Kodi has not reached. The tests the skin makes go to extras/endchips.json for the helper.

0.58.4 (user 2026-12-10 "fix for other views"): every library view in every theme, not only the Fused Glass
List view. The views are found by their include (a 5xx list or panel inside), followed through <include> and
$VAR / $EXP; lists whose rows draw chips get the flip pair of item layouts; extras/endchips.json lists the views' ids
for the helper (it reads the one on screen).

0.59.0: a TV show, season or set has no file: its FileNameAndPath is empty, and String.Contains(anything,<empty>) is true in
Kodi, so every show had an "8K" chip in Aeon's List view and "TRUEHD ATMOS . . DV . 4K" in its facts. Every test on
aeon.tail now asks for a path first (!String.IsEmpty(<path>) + String.Contains(...)).

Idempotent: the wrappers are taken off before they are put on again. Run it after every generator that rewrites the
Fused List view or the chip variables (fg_lib*, chipw_0571, chipclip_0571, rowleft_0571 ...). EP_ variables are never
rewritten (a self-referencing $VAR crashes Kodi 22 on window load)."""
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.dirname(HERE)
XML = os.path.join(SKIN, '1080i')
FIELDS = ('VideoResolution', 'HdrType', 'AudioCodec', 'AudioChannels', 'VideoAspect')
OPS = {'String.IsEqual': 'eq', 'String.StartsWith': 'sw', 'String.EndsWith': 'ew', 'String.Contains': 'has',
       'Integer.IsEqual': 'eq'}
ASPECTS = ('1.00', '1.19', '1.33', '1.37', '1.43', '1.66', '1.78', '1.85', '1.90', '2.00', '2.20', '2.35', '2.40',
           '2.55', '2.76')
PATH = 'ListItem.FileNameAndPath'
KEEP = ('Includes_VideoInfo.xml', 'DialogVideoInfo.xml')     # info page files: their definitions are copied, never rewritten
COPY = 'EPC_'
F_RE = '|'.join(FIELDS)


def clean(test):
    return ''.join(ch if ch.isalnum() else '_' for ch in (test or '').lower())


def prop(field, op=None, test=None):
    if op is None:
        return 'Window(Home).Property(aeon.tail.%s)' % field.lower()
    return 'Window(Home).Property(aeon.tail.%s.%s.%s)' % (field.lower(), op, clean(test))


# --- unwrap: our four wrapper shapes back to the original test -------------------------------------------------------
# 0.58.4: the atom may read a container's focused item (Container(526).ListItem.F, the Fused Glass views' info panels);
# the wrapper then tests that container's path
P = r'Window\(Home\)\.Property\(aeon\.tail\.[a-z0-9_.]+\)'
C = r'(?P<c>(?:Container\(\d+\)\.)?)'
UNWRAP = [
    (re.compile(r'\[String\.IsEmpty\(%sListItem\.(?P<f>%s)\) \+ (?P<n>\[String\.IsEmpty\((?P=c)ListItem\.FileNameAndPath\) \| )?!String\.Contains\(%s,(?P=c)ListItem\.FileNameAndPath\)(?(n)\])\]' % (C, F_RE, P)),
     lambda m: 'String.IsEmpty(%sListItem.%s)' % (m.group('c'), m.group('f'))),
    (re.compile(r'\[!String\.IsEmpty\(%sListItem\.(?P<f>%s)\) \| (?P<n>\[!String\.IsEmpty\((?P=c)ListItem\.FileNameAndPath\) \+ )?String\.Contains\(%s,(?P=c)ListItem\.FileNameAndPath\)(?(n)\])\]' % (C, F_RE, P)),
     lambda m: '!String.IsEmpty(%sListItem.%s)' % (m.group('c'), m.group('f'))),
    (re.compile(r'\[(?P<a>(?:String|Integer)\.\w+\(%sListItem\.(?:%s),[^)]*\)) \| \[String\.IsEmpty\((?P=c)ListItem\.(?:%s)\) \+ '
                r'(?:!String\.IsEmpty\((?P=c)ListItem\.FileNameAndPath\) \+ )?String\.Contains\(%s,(?P=c)ListItem\.FileNameAndPath\)\]\]' % (C, F_RE, F_RE, P)),
     lambda m: m.group('a')),
    (re.compile(r'\[!(?P<a>(?:String|Integer)\.\w+\(%sListItem\.(?:%s),[^)]*\)) \+ \[!String\.IsEmpty\((?P=c)ListItem\.(?:%s)\) \| '
                r'(?:String\.IsEmpty\((?P=c)ListItem\.FileNameAndPath\) \| )?!String\.Contains\(%s,(?P=c)ListItem\.FileNameAndPath\)\]\]' % (C, F_RE, F_RE, P)),
     lambda m: '!' + m.group('a')),
]
ATOM = re.compile(r'(!?)((?:String|Integer)\.\w+)\(((?:Container\(\d+\)\.)?)ListItem\.(%s)(?:,([^)]*))?\)' % F_RE)
ASPECT_INFO = re.compile(r'\$INFO\[((?:Container\(\d+\)\.)?)ListItem\.VideoAspect\]')
ASPECT_VAR = re.compile(r'\$VAR\[EP_VideoAspect(?:_(\d+))?\]')
ASPECT_USED = set()      # '' or container ids whose aspect text was replaced


def aspect_var(c):
    cid = re.sub(r'\D', '', c)
    ASPECT_USED.add(cid)
    return '$VAR[EP_VideoAspect%s]' % ('_' + cid if cid else '')


def unwrap(text):
    for rx, fn in UNWRAP:
        text = rx.sub(fn, text)
    text = re.sub(r'\$(VAR|EXP)\[EPC_', lambda m: '$%s[' % m.group(1), text)
    return ASPECT_VAR.sub(lambda m: '$INFO[%sListItem.VideoAspect]' % ('Container(%s).' % m.group(1) if m.group(1) else ''),
                          text)


def wrap(text, tests, skipped):
    def one(m):
        neg, fn, c, field, arg = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        path = c + PATH
        atom = '%s(%sListItem.%s%s)' % (fn, c, field, (',' + arg) if arg is not None else '')
        if fn == 'String.IsEmpty':
            if neg:
                return '[!%s | [!String.IsEmpty(%s) + String.Contains(%s,%s)]]' % (atom, path, prop(field), path)
            return '[%s + [String.IsEmpty(%s) | !String.Contains(%s,%s)]]' % (atom, path, prop(field), path)
        op = OPS.get(fn)
        if op is None or arg is None:
            skipped.add(m.group(0))
            return m.group(0)
        tests.add((field, op, arg.strip()))
        key = prop(field, op, arg.strip())
        if neg:
            return '[!%s + [!String.IsEmpty(%sListItem.%s) | String.IsEmpty(%s) | !String.Contains(%s,%s)]]' % (atom, c, field, path, key, path)
        return '[%s | [String.IsEmpty(%sListItem.%s) + !String.IsEmpty(%s) + String.Contains(%s,%s)]]' % (atom, c, field, path, key, path)
    text = ATOM.sub(one, text)
    return ASPECT_INFO.sub(lambda m: aspect_var(m.group(1)), text)


def span(text, start):
    """the control that starts at `start` up to its own </control>"""
    i = text.index(start)
    depth = 0
    for m in re.finditer(r'<control\b|</control>', text[i:]):
        depth += -1 if m.group(0) == '</control>' else 1
        if depth == 0:
            return i, i + m.end()
    raise ValueError('no end for %s' % start)


DEF = re.compile(r'(<(variable|expression) name="([^"]+)"[^>]*>)(.*?)(</\2>)', re.S)
VIEW = re.compile(r'<control type="(?:list|panel|fixedlist|wraplist)" id="(5\d\d)">')
FIELD = re.compile(r'(?<![\w])(?:Container\(\d+\)\.)?ListItem\.(?:%s)\b' % F_RE)

# Kodi re-reads a row's labels only when the row is laid out again; rows drawn before the helper published (the wrapped
# last row at open, rows after a letter jump) would keep empty chip texts. A list lays every row out again when the
# condition of the item layout in use turns false, so every item / focused layout of a list whose rows draw chips is
# written twice, on opposite sides of aeon.tail.flip, which the helper turns over after each publish.
FLIP = 'Window(Home).Property(aeon.tail.flip)'
ON, OFF = 'String.IsEmpty(%s)' % FLIP, '!String.IsEmpty(%s)' % FLIP
FLIPPED = re.compile(r'<!--ecf-->(<(itemlayout|focusedlayout)\b[^>]*(?<!/)>.*?</\2>)<\2\b[^>]*(?<!/)>.*?</\2><!--/ecf-->', re.S)
# 0.58.0 (List view only): the row in include EP_510_Row, used by two item layouts
ROW = 'EP_510_Row'
LAYOUT = '<itemlayout width="1053" height="92">'
SPLIT = ('<itemlayout width="1053" height="92" condition="String.IsEmpty(%s)"><include>%s</include></itemlayout>'
         '<itemlayout width="1053" height="92" condition="!String.IsEmpty(%s)"><include>%s</include></itemlayout>'
         % (FLIP, ROW, FLIP, ROW))
BLOCK = re.compile(r'\t<!-- endchips_0580 -->.*?<!-- /endchips_0580 -->\r?\n', re.S)
INC = re.compile(r'<include name="%s">(.*?)</include><!-- /%s -->' % (ROW, ROW), re.S)


def unflip(text):
    def one(m):
        lay = m.group(1)
        lay = lay.replace(' condition="%s"' % ON, '')
        return re.sub(r' condition="\[(.*)\] \+ %s"' % re.escape(ON), lambda c: ' condition="%s"' % c.group(1), lay, 1)
    return FLIPPED.sub(one, text)


def flip(layout):
    m = re.match(r'<(itemlayout|focusedlayout)\b([^>]*)>', layout)
    attrs = m.group(2)
    c = re.search(r' condition="([^"]*)"', attrs)
    def with_cond(extra):
        if c:
            return layout.replace(c.group(0), ' condition="[%s] + %s"' % (c.group(1), extra), 1)
        return layout.replace(m.group(0), '<%s%s condition="%s">' % (m.group(1), attrs, extra), 1)
    return '<!--ecf-->' + with_cond(ON) + with_cond(OFF) + '<!--/ecf-->'


def restore(fused):
    """Includes_Fused.xml as it was before the 0.58.0 layout split (the row back in the list, the block gone)"""
    m = INC.search(fused)
    if m and SPLIT in fused:
        fused = fused.replace(SPLIT, LAYOUT + m.group(1) + '</itemlayout>')
    return BLOCK.sub('', fused)


def includes(text):
    """{name: (start, end)} of the include definitions in a file (nested <include> references counted)"""
    out, depth, start, name = {}, 0, None, None
    for m in re.finditer(r'<include\b([^>]*?)(/?)>|</include>', text):
        if m.group(0) == '</include>':
            depth -= 1
            if depth == 0 and start is not None:
                out.setdefault(name, (start, m.end()))
                start = None
            continue
        if m.group(2):
            continue
        if depth == 0:
            n = re.search(r'\bname="([^"]+)"', m.group(1))
            start, name = (m.start(), n.group(1)) if n else (None, None)
        depth += 1
    return out


def refs(s):
    return [a or b.strip() for a, b in re.findall(r'<include content="([^"]+)"|<include(?:\s[^>]*)?>([^<]+)</include>', s)
            if (a or b.strip())]


def layouts(s):
    return list(re.finditer(r'<(itemlayout|focusedlayout)\b[^>]*(?<!/)>.*?</\1>', s, re.S))


def main():
    files = {}
    for path in glob.glob(os.path.join(XML, '*.xml')):
        with io.open(path, encoding='utf-8', newline='') as f:
            files[os.path.basename(path)] = f.read()
    disk = dict(files)
    files['Includes_Fused.xml'] = restore(files['Includes_Fused.xml'])
    files = {n: unwrap(unflip(t)) for n, t in files.items()}
    if '--undo' in sys.argv:          # the skin as before this generator (run it before re-running other generators)
        for name, text in files.items():
            if text != disk[name]:
                with io.open(os.path.join(XML, name), 'w', encoding='utf-8', newline='') as f:
                    f.write(text)
                print('restored', name)
        return
    incs = {}
    for name, text in files.items():
        for nm, span_ in includes(text).items():
            incs.setdefault(nm, (name, span_))
    bodies = {}
    for name, text in files.items():
        for m in DEF.finditer(text):
            bodies.setdefault((m.group(2), m.group(3)), []).append(m.group(4))

    def reach_defs(s, seen):
        todo = [s]
        while todo:
            x = todo.pop()
            for kind, nm in [('variable', n) for n in re.findall(r'\$VAR\[([^\],]+)', x)] + \
                            [('expression', n) for n in re.findall(r'\$EXP\[([^\],]+)', x)]:
                if (kind, nm) in seen or (kind, nm) not in bodies or nm.startswith('EP_'):
                    continue
                seen.add((kind, nm))
                todo += bodies[(kind, nm)]

    def inc_text(nm):
        f, (a, b) = incs[nm]
        return files[f][a:b]

    def touches(s, seen_inc=None):
        """does this text (with its includes and $VAR / $EXP) draw a chip field?"""
        seen_inc = set() if seen_inc is None else seen_inc
        defs = set()
        reach_defs(s, defs)
        if FIELD.search(s) or any(FIELD.search(b) for k in defs for b in bodies[k]):
            return True
        for nm in refs(s):
            if nm in incs and nm not in seen_inc:
                seen_inc.add(nm)
                if touches(inc_text(nm), seen_inc):
                    return True
        return False
    # the views: includes holding a 5xx list / panel, and every include they reach
    roots = sorted(nm for nm in incs if VIEW.search(inc_text(nm)) and incs[nm][0] not in KEEP and touches(inc_text(nm)))
    wrap_inc, todo = set(), list(roots)
    while todo:
        nm = todo.pop()
        if nm in wrap_inc or nm not in incs:
            continue
        wrap_inc.add(nm)
        todo += refs(inc_text(nm))
    kept = sorted(nm for nm in wrap_inc if incs[nm][0] in KEEP)
    if kept:
        raise SystemExit('views reach includes of the info pages: %s' % kept)
    view_ids = sorted(set(i for nm in roots for i in VIEW.findall(inc_text(nm))))
    seen = set()
    for nm in wrap_inc:
        reach_defs(inc_text(nm), seen)
    tests, skipped = set(), set()
    changed = {}
    copies = set(nm for name in KEEP for m in DEF.finditer(files.get(name, '')) for nm in [m.group(3)]
                 if (m.group(2), nm) in seen)
    copy_defs = []

    def to_copies(text):
        return re.sub(r'\$(VAR|EXP)\[(%s)([\],])' % '|'.join(re.escape(c) for c in sorted(copies)),
                      lambda m: '$%s[%s%s%s' % (m.group(1), COPY, m.group(2), m.group(3)), text) if copies else text
    flipped = []
    for name, text in files.items():
        spans = sorted((span_ for nm, (f, span_) in incs.items() if f == name and nm in wrap_inc), reverse=True)
        new = text
        for a, b in spans:
            part = new[a:b]
            # lists whose rows draw chips: the flip pair of layouts (before wrapping, on the plain text)
            if VIEW.search(part):
                out, pos = [], 0
                for m in layouts(part):
                    if touches(m.group(0)):
                        out.append(part[pos:m.start()] + flip(m.group(0)))
                        flipped.append(name)
                    else:
                        out.append(part[pos:m.end()])
                    pos = m.end()
                part = ''.join(out) + part[pos:]
            new = new[:a] + to_copies(wrap(part, tests, skipped)) + new[b:]

        def redo(m):
            if (m.group(2), m.group(3)) not in seen:
                return m.group(0)
            body = to_copies(wrap(m.group(4), tests, skipped))
            if name in KEEP:
                copy_defs.append(m.group(1).replace('name="%s"' % m.group(3), 'name="%s%s"' % (COPY, m.group(3)), 1)
                                 + body + m.group(5))
                return m.group(0)
            return m.group(1) + body + m.group(5)
        new = DEF.sub(redo, new)
        if new != text:
            changed[name] = new
    # EP_VideoAspect: Kodi's own text first, then the helper's aspect for a row Kodi has not reached
    for v in ASPECTS:
        tests.add(('VideoAspect', 'eq', v))
    ep = []
    for cid in sorted(ASPECT_USED | {''}):
        c = 'Container(%s).' % cid if cid else ''
        ep.append('<variable name="EP_VideoAspect%s"><!-- endchips_0580: never rewritten -->' % ('_' + cid if cid else ''))
        ep.append('\t\t<value condition="!String.IsEmpty(%sListItem.VideoAspect)">$INFO[%sListItem.VideoAspect]</value>' % (c, c))
        for v in ASPECTS:
            ep.append('\t\t<value condition="!String.IsEmpty(%s%s) + String.Contains(%s,%s%s)">%s</value>' % (c, PATH, prop('VideoAspect', 'eq', v), c, PATH, v))
        ep.append('\t</variable>')
    fused = changed.get('Includes_Fused.xml', files['Includes_Fused.xml'])
    nl = '\r\n' if '\r\n' in fused else '\n'
    block = ('\t<!-- endchips_0580 -->' + nl + '\t' + nl.join(ep) + nl + ''.join('\t' + d + nl for d in copy_defs)
             + '\t<!-- /endchips_0580 -->' + nl)
    i = fused.index('<includes>') + len('<includes>')
    j = fused.index('\n', i) + 1
    changed['Includes_Fused.xml'] = fused[:j] + block + fused[j:]
    for name, text in changed.items():
        for m in DEF.finditer(text):
            if m.group(3).startswith('EP_') and ('$VAR[%s]' % m.group(3)) in m.group(4):  # EP_VideoAspect*
                raise SystemExit('self-reference in %s' % m.group(3))
    for name, text in changed.items():
        if text != disk.get(name):
            with io.open(os.path.join(XML, name), 'w', encoding='utf-8', newline='') as f:
                f.write(text)
    extras = os.path.join(SKIN, 'extras')
    if not os.path.isdir(extras):
        os.makedirs(extras)
    with io.open(os.path.join(extras, 'endchips.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'about': 'written by _src/endchips_0580.py: the chip tests the library views make and the '
                                     'views\' list ids; script.aeon.helper publishes aeon.tail.<field>.<op>.<test>',
                            'views': [int(v) for v in view_ids],
                            'tests': sorted([list(t) for t in tests])}, indent=1) + '\n')
    print('views', len(roots), 'ids', view_ids)
    print('includes wrapped', len(wrap_inc), 'definitions reached', len(seen), 'layouts flipped', len(flipped))
    print('files changed', sorted(n for n in changed if changed[n] != disk.get(n)))
    print('tests', len(tests), 'skipped', sorted(skipped))
    print('wrappers per file', {n: changed[n].count('Window(Home).Property(aeon.tail.') for n in changed})


if __name__ == '__main__':
    main()
