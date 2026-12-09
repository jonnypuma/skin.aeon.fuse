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
VIEWS = (('Includes_Fused.xml', '<control type="fixedlist" id="510">'),)
PATH = 'ListItem.FileNameAndPath'
KEEP = ('Includes_VideoInfo.xml',)     # info page files: their definitions are copied, never rewritten
COPY = 'EPC_'
F_RE = '|'.join(FIELDS)


def clean(test):
    return ''.join(ch if ch.isalnum() else '_' for ch in (test or '').lower())


def prop(field, op=None, test=None):
    if op is None:
        return 'Window(Home).Property(aeon.tail.%s)' % field.lower()
    return 'Window(Home).Property(aeon.tail.%s.%s.%s)' % (field.lower(), op, clean(test))


# --- unwrap: our four wrapper shapes back to the original test -------------------------------------------------------
P = r'Window\(Home\)\.Property\(aeon\.tail\.[a-z0-9_.]+\)'
UNWRAP = [
    (re.compile(r'\[String\.IsEmpty\(ListItem\.(%s)\) \+ !String\.Contains\(%s,ListItem\.FileNameAndPath\)\]' % (F_RE, P)),
     lambda m: 'String.IsEmpty(ListItem.%s)' % m.group(1)),
    (re.compile(r'\[!String\.IsEmpty\(ListItem\.(%s)\) \| String\.Contains\(%s,ListItem\.FileNameAndPath\)\]' % (F_RE, P)),
     lambda m: '!String.IsEmpty(ListItem.%s)' % m.group(1)),
    (re.compile(r'\[(?P<a>(?:String|Integer)\.\w+\(ListItem\.(?:%s),[^)]*\)) \| \[String\.IsEmpty\(ListItem\.(?:%s)\) \+ '
                r'String\.Contains\(%s,ListItem\.FileNameAndPath\)\]\]' % (F_RE, F_RE, P)),
     lambda m: m.group('a')),
    (re.compile(r'\[!(?P<a>(?:String|Integer)\.\w+\(ListItem\.(?:%s),[^)]*\)) \+ \[!String\.IsEmpty\(ListItem\.(?:%s)\) \| '
                r'!String\.Contains\(%s,ListItem\.FileNameAndPath\)\]\]' % (F_RE, F_RE, P)),
     lambda m: '!' + m.group('a')),
]
ATOM = re.compile(r'(!?)((?:String|Integer)\.\w+)\(ListItem\.(%s)(?:,([^)]*))?\)' % F_RE)


def unwrap(text):
    for rx, fn in UNWRAP:
        text = rx.sub(fn, text)
    text = re.sub(r'\$(VAR|EXP)\[EPC_', lambda m: '$%s[' % m.group(1), text)
    return text.replace('$VAR[EP_VideoAspect]', '$INFO[ListItem.VideoAspect]')


def wrap(text, tests, skipped):
    def one(m):
        neg, fn, field, arg = m.group(1), m.group(2), m.group(3), m.group(4)
        atom = '%s(ListItem.%s%s)' % (fn, field, (',' + arg) if arg is not None else '')
        if fn == 'String.IsEmpty':
            if neg:
                return '[!%s | String.Contains(%s,%s)]' % (atom, prop(field), PATH)
            return '[%s + !String.Contains(%s,%s)]' % (atom, prop(field), PATH)
        op = OPS.get(fn)
        if op is None or arg is None:
            skipped.add(m.group(0))
            return m.group(0)
        tests.add((field, op, arg.strip()))
        key = prop(field, op, arg.strip())
        if neg:
            return '[!%s + [!String.IsEmpty(ListItem.%s) | !String.Contains(%s,%s)]]' % (atom, field, key, PATH)
        return '[%s | [String.IsEmpty(ListItem.%s) + String.Contains(%s,%s)]]' % (atom, field, key, PATH)
    text = ATOM.sub(one, text)
    return text.replace('$INFO[ListItem.VideoAspect]', '$VAR[EP_VideoAspect]')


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

# Kodi re-reads a row's labels only when the row is laid out again; rows drawn before the helper published (the wrapped
# last row at open, rows after a letter jump) would keep empty chip texts. A list lays every row out again when the
# condition of the item layout in use turns false, so the row sits in one include used by two item layouts on
# opposite sides of aeon.tail.flip, which the helper turns over after each publish.
FLIP = 'Window(Home).Property(aeon.tail.flip)'
ROW = 'EP_510_Row'
LAYOUT = '<itemlayout width="1053" height="92">'
SPLIT = ('<itemlayout width="1053" height="92" condition="String.IsEmpty(%s)"><include>%s</include></itemlayout>'
         '<itemlayout width="1053" height="92" condition="!String.IsEmpty(%s)"><include>%s</include></itemlayout>'
         % (FLIP, ROW, FLIP, ROW))
BLOCK = re.compile(r'\t<!-- endchips_0580 -->.*?<!-- /endchips_0580 -->\r?\n', re.S)
INC = re.compile(r'<include name="%s">(.*?)</include><!-- /%s -->' % (ROW, ROW), re.S)


def restore(fused):
    """Includes_Fused.xml as it was before this generator's layout split (the row back in the list, the block gone)"""
    m = INC.search(fused)
    if m and SPLIT in fused:
        fused = fused.replace(SPLIT, LAYOUT + m.group(1) + '</itemlayout>')
    return BLOCK.sub('', fused)


def split(fused):
    """the List view's item layout into the include; returns (text, include definition)"""
    a, b = span(fused, VIEWS[0][1])
    c = fused[a:b]
    i = c.index(LAYOUT)
    j = c.index('</itemlayout>', i)
    body = c[i + len(LAYOUT):j]
    c = c[:i] + SPLIT + c[j + len('</itemlayout>'):]
    return fused[:a] + c + fused[b:], '<include name="%s">%s</include><!-- /%s -->' % (ROW, body, ROW)


def main():
    files = {}
    for path in glob.glob(os.path.join(XML, '*.xml')):
        with io.open(path, encoding='utf-8', newline='') as f:
            files[os.path.basename(path)] = f.read()
    disk = dict(files)
    files['Includes_Fused.xml'] = restore(files['Includes_Fused.xml'])
    if '--undo' in sys.argv:          # the skin as before this generator (run it before re-running other generators)
        for name, text in files.items():
            back = unwrap(text)
            if back != disk[name]:
                with io.open(os.path.join(XML, name), 'w', encoding='utf-8', newline='') as f:
                    f.write(back)
                print('restored', name)
        return
    defs = {}
    for name, text in files.items():
        for m in DEF.finditer(text):
            defs.setdefault((m.group(2), m.group(3)), []).append(name)
    # the views' text, unwrapped, and everything it reaches
    seen, todo = set(), []
    for fname, start in VIEWS:
        a, b = span(files[fname], start)
        todo.append(unwrap(files[fname][a:b]))
    bodies = {}
    for name, text in files.items():
        for m in DEF.finditer(text):
            bodies.setdefault((m.group(2), m.group(3)), []).append(unwrap(m.group(4)))
    while todo:
        s = todo.pop()
        for kind, nm in [('variable', n) for n in re.findall(r'\$VAR\[([^\],]+)', s)] + \
                        [('expression', n) for n in re.findall(r'\$EXP\[([^\],]+)', s)]:
            if (kind, nm) in seen or (kind, nm) not in bodies or nm.startswith('EP_'):
                continue
            seen.add((kind, nm))
            todo += bodies[(kind, nm)]
    tests, skipped = set(), set()
    changed = {}
    # definitions in the info page files stay as they are (the info pages are hands off): the List view gets copies
    copies = set(nm for name in KEEP for m in DEF.finditer(files.get(name, '')) for nm in [m.group(3)]
                 if (m.group(2), nm) in seen)
    copy_defs = []

    def to_copies(text):
        return re.sub(r'\$(VAR|EXP)\[(%s)([\],])' % '|'.join(re.escape(c) for c in sorted(copies)),
                      lambda m: '$%s[%s%s%s' % (m.group(1), COPY, m.group(2), m.group(3)), text) if copies else text
    for name, text in files.items():
        new = text
        for fname, start in VIEWS:
            if fname == name:
                a, b = span(new, start)
                new = new[:a] + to_copies(wrap(unwrap(new[a:b]), tests, skipped)) + new[b:]

        def redo(m):
            if (m.group(2), m.group(3)) not in seen:
                return m.group(0)
            body = to_copies(wrap(unwrap(m.group(4)), tests, skipped))
            if name in KEEP:
                copy_defs.append(m.group(1).replace('name="%s"' % m.group(3), 'name="%s%s"' % (COPY, m.group(3)), 1)
                                 + body + m.group(5))
                return m.group(1) + unwrap(m.group(4)) + m.group(5)
            return m.group(1) + body + m.group(5)
        new = DEF.sub(redo, new)
        if new != text:
            changed[name] = new
    # EP_VideoAspect: Kodi's own text first, then the helper's aspect for a row Kodi has not reached
    for v in ASPECTS:
        tests.add(('VideoAspect', 'eq', v))
    ep = ['<variable name="EP_VideoAspect"><!-- endchips_0580: never rewritten -->',
          '\t\t<value condition="!String.IsEmpty(ListItem.VideoAspect)">$INFO[ListItem.VideoAspect]</value>']
    for v in ASPECTS:
        ep.append('\t\t<value condition="String.Contains(%s,%s)">%s</value>' % (prop('VideoAspect', 'eq', v), PATH, v))
    ep.append('\t</variable>')
    fused = changed.get('Includes_Fused.xml', files['Includes_Fused.xml'])
    nl = '\r\n' if '\r\n' in fused else '\n'
    fused, row = split(fused)
    block = ('\t<!-- endchips_0580 -->' + nl + '\t' + nl.join(ep) + nl + ''.join('\t' + d + nl for d in copy_defs)
             + '\t' + row + nl
             + '\t<!-- /endchips_0580 -->' + nl)
    i = fused.index('<includes>') + len('<includes>')
    j = fused.index('\n', i) + 1
    changed['Includes_Fused.xml'] = fused[:j] + block + fused[j:]
    # no EP_ variable may reach itself
    for name, text in changed.items():
        for m in DEF.finditer(text):
            if m.group(3).startswith('EP_') and ('$VAR[%s]' % m.group(3)) in m.group(4):
                raise SystemExit('self-reference in %s' % m.group(3))
    for name, text in changed.items():
        if text != disk.get(name):
            with io.open(os.path.join(XML, name), 'w', encoding='utf-8', newline='') as f:
                f.write(text)
    extras = os.path.join(SKIN, 'extras')
    if not os.path.isdir(extras):
        os.makedirs(extras)
    with io.open(os.path.join(extras, 'endchips.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'about': 'written by _src/endchips_0580.py: the chip tests the List view rows make; '
                                     'script.aeon.helper publishes aeon.tail.<field>.<op>.<test> for them',
                            'tests': sorted([list(t) for t in tests])}, indent=1) + '\n')
    print('definitions reached', len(seen), 'files changed', sorted(n for n in changed if changed[n] != disk.get(n)))
    print('tests', len(tests), 'skipped', sorted(skipped))
    counts = {}
    for name in changed:
        counts[name] = changed[name].count('Window(Home).Property(aeon.tail.')
    print('wrappers per file', counts)


if __name__ == '__main__':
    main()
