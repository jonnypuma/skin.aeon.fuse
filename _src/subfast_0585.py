"""0.58.5 (user 2026-12-11): Home's category labels (Recently added episodes, In progress shows ...) appear at once.

They read the shared submenu list 9391, whose path follows the focused Home item, so every move left / right made
Kodi throw it away and ask script.skinvariables (Python) again: 0.7 s for TV shows, 2 s for Music on the box. The
user: submenus should only reload when their items are changed in the settings.

Movies / TV shows / Music already have their own lists 93911-93913 (home_preload.py; they reload only when the
settings editor sets SkinVariables.ShortcutsNode.Reload, and since 0.57.8 not on play / stop). This adds 93914 for
Power and points every read of 9391 at the focused item's own list:
- a value / term / line that names its item (ListItem.Label2,<sec>) reads that item's list;
- the Home row include gets a subid param;
- generic variables get a copy per item first (condition $EXP[Aeon_SubFast_<sec>]: that item focused and its list
  filled), expressions an OR per item; anything else (an item without its own list) keeps 9391;
- the Fused Glass tab labels read $VAR[Aeon_SubLabelN].
Re-runnable: copies are marked by Aeon_SubFast, direct reads leave no 9391 behind. Run after home_preload.py and
homeq_0578.py (Home generators)."""
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
SECS = (('movies', '93911'), ('tv', '93912'), ('music', '93913'), ('power', '93914'))
SID = dict(SECS)
C = 'Container(9391)'


def rd(f):
    return open(os.path.join(D, f), encoding='utf-8').read()


def wr(f, t):
    open(os.path.join(D, f), 'w', encoding='utf-8', newline='').write(t)


def named(text):
    """the item a piece of skin code is about (the last ListItem.Label2,<sec> before its first 9391), or None"""
    i = text.find(C)
    secs = re.findall(r'ListItem\.Label2,(\w+)\)', text[:i] if i >= 0 else text)
    return secs[-1] if secs and secs[-1] in SID else None


def direct(text):
    """replace each 9391 by the list of the item named nearest before it"""
    out, last = [], 0
    for m in re.finditer(re.escape(C), text):
        secs = re.findall(r'ListItem\.Label2,(\w+)\)', text[:m.start()])
        sec = secs[-1] if secs else None
        if sec not in SID:
            return None
        out.append(text[last:m.start()] + 'Container(%s)' % SID[sec])
        last = m.end()
    out.append(text[last:])
    return ''.join(out)


def home():
    t = rd('Includes_Aeon_Home.xml')
    if 'id="93914"' not in t:
        a = t.index('<control type="list" id="93913">')
        b = t.index('</control>', a) + len('</control>')
        t = t[:b] + ('\n\t\t<!-- 0.58.5: Power\'s own submenu list (_src/subfast_0585.py) -->'
                     '\n\t\t<control type="list" id="93914">'
                     '\n\t\t\t<left>2000</left><top>80</top><width>10</width><height>10</height>'
                     '\n\t\t\t<itemlayout width="10" height="10"/><focusedlayout width="10" height="10"/>'
                     '\n\t\t\t<content sortby="playlist">plugin://script.skinvariables/?info=get_shortcuts_node&amp;menu=aeonmenu&amp;skin=skin.aeon.fuse&amp;mode=submenu&amp;guid=guid-aeon0004$INFO[Window(Home).Property(SkinVariables.ShortcutsNode.Reload),&amp;reload=,]</content>'
                     '\n\t\t</control>') + t[b:]
    # the row include: subid param, then its reads
    a = t.index('<include name="Aeon_H_Strip">')
    e = t.index('</definition>', a)
    body = t[a:e]
    if '<param name="subid">' not in body:
        body = body.replace('<param name="sec">movies</param>', '<param name="sec">movies</param>\n\t\t<param name="subid">93911</param>', 1)
    body = body.replace(C, 'Container($PARAM[subid])')
    t = t[:a] + body + t[e:]
    for sid, sec in (('9301', '93911'), ('9302', '93912'), ('9303', '93913')):
        pat = '<param name="id" value="%s"/>' % sid
        i = t.index(pat)
        j = t.index('</include>', i)
        if '<param name="subid"' not in t[i:j]:
            t = t[:i] + pat + '\n\t\t\t<param name="subid" value="%s"/>' % sec + t[i + len(pat):]
    # anything else in the file that names its item
    t = '\n'.join(direct(l) or l if C in l else l for l in t.split('\n'))
    wr('Includes_Aeon_Home.xml', t)
    return t.count(C)


def timers():
    t = rd('Timers.xml')
    t = '\n'.join(direct(l) or l if C in l else l for l in t.split('\n'))
    wr('Timers.xml', t)
    return t.count(C)


def fused():
    t = rd('Includes_Fused.xml')
    t = re.sub(r'\$INFO\[Container\(9391\)\.ListItemAbsolute\((\d)\)\.Label\]',
               lambda m: '$VAR[Aeon_SubLabel%d]' % (int(m.group(1)) + 1), t)
    wr('Includes_Fused.xml', t)
    return t.count(C)


def sub():
    t = rd('Includes_Aeon_Sub.xml')
    if 'name="Aeon_SubFast_movies"' not in t:
        defs = ''.join('\t<expression name="Aeon_SubFast_%s">String.IsEqual(Container(9000).ListItem.Label2,%s) + '
                       'Integer.IsGreater(Container(%s).NumItems,0)</expression>\n' % (s, s, i) for s, i in SECS)
        defs += '\t<expression name="Aeon_SubFast_any">%s</expression>\n' % ' | '.join('$EXP[Aeon_SubFast_%s]' % s for s, _ in SECS)
        k = t.index('\t<variable name="Aeon_H_NodeGuid">')
        t = t[:k] + '\t<!-- 0.58.5: the focused Home item reads its own submenu list (_src/subfast_0585.py) -->\n' + defs + t[k:]

    def var(m):
        whole = m.group(0)
        if C not in whole or 'Aeon_SubFast' in whole:
            return whole
        own = re.match(r'<variable name="\w+_(movies|tv|music|power)">', whole)
        if own:     # a variable of one item (Aeon_StripSort_tv ...): that item's list
            return whole.replace(C, 'Container(%s)' % SID[own.group(1)])

        def val(v):
            cond, body = v.group(1), v.group(2)
            if C not in v.group(0):
                return v.group(0)
            d = direct(v.group(0))
            if d:
                return d
            outs = []
            for s, i in SECS:
                c2 = '$EXP[Aeon_SubFast_%s]' % s + (' + [%s]' % cond.replace(C, 'Container(%s)' % i) if cond else '')
                outs.append('<value condition="%s">%s</value>' % (c2, body.replace(C, 'Container(%s)' % i)))
            return '\n\t\t'.join(outs + [v.group(0)])
        return re.sub(r'<value(?: condition="([^"]*)")?>(.*?)</value>', val, whole, flags=re.S)
    t = re.sub(r'<variable name="[^"]+">.*?</variable>', var, t, flags=re.S)

    def exp(m):
        name, e = m.group(1), m.group(2)
        if C not in e or 'Aeon_SubFast' in e:
            return m.group(0)
        # terms that name their item: [[Label2,movies + ... 9391 ...] | [...]]
        terms = None
        mm = re.fullmatch(r'\[(.*)\]', e, flags=re.S)
        if mm:
            parts, depth, cur = [], 0, ''
            for ch in mm.group(1):
                if ch == '[':
                    depth += 1
                elif ch == ']':
                    depth -= 1
                if ch == '|' and depth == 0:
                    parts.append(cur)
                    cur = ''
                else:
                    cur += ch
            parts.append(cur)
            fixed = [direct(p) if C in p else p for p in parts]
            if all(f is not None for f in fixed) and len(parts) > 1:
                terms = '[' + '|'.join(fixed) + ']'
        if terms is None:
            d = direct(e)
            if d:
                terms = d
        if terms is None:
            terms = ' | '.join(['[$EXP[Aeon_SubFast_%s] + [%s]]' % (s, e.replace(C, 'Container(%s)' % i)) for s, i in SECS]
                               + ['[!$EXP[Aeon_SubFast_any] + [%s]]' % e])
        return '<expression name="%s">%s</expression>' % (name, terms)
    t = re.sub(r'<expression name="([^"]+)">(.*?)</expression>', exp, t, flags=re.S)
    wr('Includes_Aeon_Sub.xml', t)
    return t.count(C)


if __name__ == '__main__':
    print('subfast: 9391 reads left - home %d, timers %d, fused %d, sub %d (sub keeps the fallback copies)'
          % (home(), timers(), fused(), sub()))
