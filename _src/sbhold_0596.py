"""sbhold_0596.py [--undo]: a library view's scroll bar keeps the focus, and OK goes back to the list (0.59.6)

The user (2026-12-30): "it only lets me use the scroll bar a few times and then it loses focus and goes back to the list
itself". That was our own timer aeonsbreturn: a Kodi scroll bar takes no OK, and the user asked for one (2026-11-10: "scrolled
with scrollbar and pressed OK, then the focus should return to the list"), so the list took the focus back two seconds after
the last key press. On a list of 6,000 films a page takes about as long to draw, so it went while the user was still paging.

Now an unseen button has the focus instead of the bar. It takes over the bar's id X, so everything that points to X still
fits; the bar itself gets a number of its own (bar_id: X99, or 5200090 for 5200050) and only draws and pages (the list's
<pagecontrol>):
  Up / Down (Left / Right on a level bar)  PageUp(bar) / PageDown(bar)
  OK, Back                                 the list (Back as a number: with SetFocus(n) in <onback> Kodi 22 runs it and then
                                           goes back in the window as well, the bars had that)
  everything else                          as the bar had it
The bar's own focus colour never shows then, so its normal colour is a $VAR that turns into the focus colour with the button.

Run it after any generator that writes a library view (fg_lib*, aeon_lib*, libbars*, fgsfiles ...). Running it twice changes
nothing. The planner, the add-on browser and the settings windows keep their plain bars (they never had the timer); the file
manager keeps its own timer (Kodi hangs when it refreshes with the focus outside a list, see aeonfmsb in Timers.xml).
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '1080i')
FILES = ('Includes_Aeon_MusicLib.xml', 'Includes_Aeon_Pics.xml', 'Includes_Aeon_Video.xml', 'Includes_Aeon_Views2.xml',
         'Includes_Aeon_Views3.xml', 'Includes_Views.xml', 'Includes_FGSWin.xml', 'Includes_Fused.xml')
VARS = 'Includes_Aeon_Sub.xml'


def bar_id(i):
    """the bar's own number. Below 2^24: Kodi keeps only 24 bits of a control id in Control.IsVisible / HasFocus, so
    520005099 was never "visible" (seen on the box 2026-12-30)."""
    new = i[:-2] + '9' + i[-1] if re.fullmatch(r'(5\d\d00|\$PARAM\[base\])5\d', i) else i + '99'
    assert not new.isdigit() or int(new) < 1 << 24, new
    return new


def old_id(n):
    return n[:-2] + '5' + n[-1] if re.fullmatch(r'(5\d\d00|\$PARAM\[base\])9\d', n) else n[:-2] if n.endswith('99') else n


# a bar's id (as written in the file) -> its list, where the bar does not say so itself
LIST = {'$PARAM[base]50': '$PARAM[cid]', '$PARAM[sid]': '$PARAM[list]', '60': '50', '5960': '50', '5103': '510', '5130': '513', '5190': '519'}
ONLY60 = 'View_50_List_L'        # of the three includes with a bar 60 only the library windows' one
SKIP_INC = ('Aeon_E_Scroll',)    # the planner's
BAR = re.compile(r'(?P<ind>[ \t]*)<control type="scrollbar" id="(?P<id>[^"]+)">(?P<body>.*?)</control>', re.S)
BTN = re.compile(r'\r?\n?[ \t]*<!-- sbhold --><control type="button" id="[^"]+">.*?</control><!-- /sbhold -->', re.S)


def read(f):
    with open(os.path.join(ROOT, f), encoding='utf-8', newline='') as h:
        return h.read()


def write(f, s):
    with open(os.path.join(ROOT, f), 'w', encoding='utf-8', newline='') as h:
        h.write(s)


def include_of(s, pos):
    k = s.rfind('<include name="', 0, pos)
    return s[k + 15:s.index('"', k + 15)] if k >= 0 else ''


def wanted(f, inc, i):
    if inc in SKIP_INC:
        return False
    if i == '60':
        return inc == ONLY60
    return i in LIST or (f == 'Includes_Fused.xml' and re.fullmatch(r'5\d\d005\d', i) is not None)


def tag(body, name):
    return ''.join(re.findall(r'<%s(?: [^>]*)?>[^<]*</%s>' % (name, name), body))


def vname(kind, a, b):
    """the variable's name from the two colours: SBH_<normal>_<focus>"""
    c = lambda x: re.sub(r'^\$VAR\[(?:Aeon_)?|\]$', '', x)
    return 'SBH_%s_%s' % (c(a), c(b))


pairs = {}        # name -> (normal, focus)
ids = set()       # the ids of the buttons, for the "is a held bar in focus" expression


def colours(body):
    for n, foc in (('texturesliderbar', 'texturesliderbarfocus'), ('textureslidernib', 'textureslidernibfocus')):
        a = re.search(r'<%s( [^>]*?)?colordiffuse="([^"]+)"' % n, body)
        b = re.search(r'<%s( [^>]*?)?colordiffuse="([^"]+)"' % foc, body)
        if not a or not b:
            continue
        name = vname(n, a.group(2), b.group(2))
        pairs[name] = (a.group(2), b.group(2))
        body = body[:a.start(2)] + '$VAR[%s]' % name + body[a.end(2):]
    return body


def button(i, body, lst):
    level = '<orientation>horizontal' in body
    back, on = ('left', 'right') if level else ('up', 'down')
    keep = ''.join(tag(body, 'on' + d) for d in ('up', 'down', 'left', 'right') if d not in (back, on))
    top = tag(body, 'on' + back)
    m = re.fullmatch(r'<onup>(\d+)</onup>', top)
    if m:        # Up on the first page goes on to the menu, as before
        prev = ('<onup condition="Container(%s).HasPrevious">PageUp(%s)</onup><onup condition="!Container(%s).HasPrevious">SetFocus(%s)</onup>'
                % (lst, bar_id(i), lst, m.group(1)))
    else:
        assert not top, (i, top)
        prev = '<on%s>PageUp(%s)</on%s>' % (back, bar_id(i), back)
    return ('<!-- sbhold --><control type="button" id="%s">%s%s<width>1</width><height>1</height><label /><texturefocus /><texturenofocus />'
            '%s<on%s>PageDown(%s)</on%s>%s<onback>%s</onback><onclick>SetFocus(%s)</onclick><visible>Control.IsVisible(%s)</visible></control><!-- /sbhold -->'
            % (i, tag(body, 'left'), tag(body, 'top'), prev, on, bar_id(i), on, keep, lst, lst, bar_id(i)))


def list_of(i, body):
    if i in LIST:
        return LIST[i]
    m = re.search(r'<onback>SetFocus\((\d+)\)</onback>', body)
    assert m, i
    return m.group(1)


def undo_text(s, table):
    s = BTN.sub('', s)
    s = re.sub(r'(<control type="scrollbar" id=")([^"]+)">', lambda m: m.group(1) + old_id(m.group(2)) + '">', s)
    s = re.sub(r'<pagecontrol>([^<]+)</pagecontrol>', lambda m: '<pagecontrol>%s</pagecontrol>' % old_id(m.group(1)), s)
    return re.sub(r'\$VAR\[(SBH_\w+)\]', lambda m: table[m.group(1)][0], s)


def var_table(s):
    return {m.group(1): (m.group(3), m.group(2)) for m in
            re.finditer(r'<variable name="(SBH_\w+)"><value condition="\$EXP\[SBH_On\]">([^<]+)</value><value>([^<]+)</value></variable>', s)}


def main():
    v = read(VARS)
    table = var_table(v)
    v = re.sub(r'\t<!-- sbhold 0\.59\.6.*?<!-- /sbhold vars -->\r?\n', '', v, flags=re.S)
    n = 0
    out = {}
    for f in FILES:
        s0 = read(f)
        s = undo_text(s0, table)
        if '--undo' not in sys.argv:
            held = set()

            def one(m):
                nonlocal n
                i, body = m.group('id'), m.group('body')
                if not wanted(f, include_of(s, m.start()), i):
                    return m.group(0)
                n += 1
                held.add(i)
                br = '\n' if '\n' in body else ''
                if '\r\n' in body:
                    br = '\r\n'
                ind = m.group('ind') if br else ''
                return ('%s<control type="scrollbar" id="%s">%s</control>%s%s%s'
                        % (m.group('ind'), bar_id(i), colours(body), br, ind, button(i, body, list_of(i, body))))
            t = BAR.sub(one, s)
            # the lists page the renumbered bar; a bar inside an include with parameters serves lists in other files (below)
            s = t
            out[f] = [s, held, s0]
        else:
            out[f] = [s, set(), s0]
    if '--undo' not in sys.argv:
        for f, (s, held, _) in out.items():
            ids.update(i for i in held if i.isdigit())
        param = set()
        for f, (s, _, _) in out.items():       # the bases of the A-Z strips and the seasons' bars, from where they are used
            for m in re.finditer(r'<include content="Aeon_[MV]_Nav">(.*?)</include>', s, re.S):
                b = re.search(r'name="base"(?: value="(\d+)"/>|>(\d+)<)', m.group(1))
                if b:
                    param.add((b.group(1) or b.group(2)) + '50')
            for m in re.finditer(r'<include content="Aeon_E_Scroll_L"(?:/>|>(.*?)</include>)', s, re.S):
                b = re.search(r'name="sid" value="(\d+)"', m.group(1) or '')
                param.add(b.group(1) if b else '5110')
        ids.update(param)
        for f, o in out.items():
            def pc(m):
                i = m.group(1)
                if i not in ids or (i == '60' and include_of(o[0], m.start()) != ONLY60):
                    return m.group(0)
                return '<pagecontrol>%s</pagecontrol>' % (bar_id(i))
            o[0] = re.sub(r'<pagecontrol>(\d+)</pagecontrol>', pc, o[0])
        nl = '\r\n' if '\r\n' in v else '\n'
        num = sorted(ids, key=int)
        block = ['\t<!-- sbhold 0.59.6 (_src/sbhold_0596.py): the library views\' scroll bars. An unseen button holds the focus for the',
                 '\t     bar, so OK works; these are the bar\'s colours without and with it. -->',
                 '\t<expression name="SBH_On">[%s]</expression>' % ' | '.join('Control.HasFocus(%s)' % i for i in num)]
        block += ['\t<variable name="%s"><value condition="$EXP[SBH_On]">%s</value><value>%s</value></variable>' % (k, b, a)
                  for k, (a, b) in sorted(pairs.items())]
        block.append('\t<!-- /sbhold vars -->')
        v = v.replace('</includes>', nl.join(block) + nl + '</includes>')
        print(n, 'bars,', len(ids), 'ids:', ' '.join(num))
        print(len(pairs), 'colour pairs:', ', '.join(sorted(pairs)))
    ch = [f for f, o in out.items() if o[0] != o[2]]
    for f in ch:
        write(f, out[f][0])
    if v != read(VARS):
        write(VARS, v)
        ch.append(VARS)
    print('changed:', ', '.join(ch) or 'nothing')


main()
