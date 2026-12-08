# -*- coding: utf-8 -*-
"""0.57.7 the information page's cast row of library titles comes from the helper, so OK on a cast member opens the
person page at once. The user, 2026-12-08, asked whether OK on a cast member should skip Kodi's slow actor search:
"Yes, skip it".

Why: Kodi's own list 50 runs no skin action on OK. Kodi first searches the library for the actor (18-24 s on the box
with its MySQL library) and only then can the 0.57.6 hook (PP_CastHop) hand over to the person page.

How: each of the two cast lists (Includes_VideoInfo.xml, written by person_0576.py's hooks) gets a twin with the same
id 50 and the same layouts, filled by plugin://script.aeon.helper/?info=playercast&dbtype=..&dbid=.. (JSON-RPC, about
0.1 s). A list with a <content> ignores Kodi's own cast, and its <onclick> runs instead of Kodi's search:
RunScript(script.aeon.helper,person,pick). Kodi finds a control id by its visibility, so Container(50).*,
Control.HasFocus(50) and every <onup>/<ondown> 50 of the page reach whichever twin is shown:
  Kodi's list   <visible>!$EXP[PP_LibCast]</visible>, in a group with the same condition (one list keeps
                allowhiddenfocus, and a hidden group is what keeps focus off it)
  the twin      <control id="50" type="list"> (attribute order swapped, so person_0576.py's count of
                '<control type="list" id="50">' still finds Kodi's two), <visible>$EXP[PP_LibCast]</visible>, its own group
The classic cast card (VidInfo_CastRow) hid itself while Container(50) is empty, and a list in a hidden group never
loads: the card also shows for a library title with a cast (ListItem.Cast). The Fused Glass style row hides no parent.
PP_LibCast: a library film, TV show or episode. Sets (list 50 = the set's films), music videos, seasons and add-on
items keep Kodi's list and the 0.57.6 route.

Run after person_0576.py. Repeatable: takes out its own twins and groups first."""
import io
import os
import re

SKIN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
X = os.path.join(SKIN, '1080i')
MARK = '<!-- 0.57.7 castrow -->'
OPEN_KODI = '<control type="list" id="50">'
OPEN_TWIN = '<control id="50" type="list">'
LIB = ('!String.IsEmpty(ListItem.DBID) + [String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow) | '
       'String.IsEqual(ListItem.DBType,episode)]')
CONTENT = ('<content>plugin://script.aeon.helper/?info=playercast&amp;dbtype=$INFO[ListItem.DBType]&amp;'
           'dbid=$INFO[ListItem.DBID]</content>')
ONCLICK = '<onclick>RunScript(script.aeon.helper,person,pick)</onclick>'
GROUP_KODI = '<control type="group">' + MARK + '<visible>!$EXP[PP_LibCast]</visible>'
GROUP_TWIN = '<control type="group">' + MARK + '<visible>$EXP[PP_LibCast]</visible>'
VIS_KODI = '<visible>!$EXP[PP_LibCast]</visible>' + MARK
CARD_VIS = ('<visible>Integer.IsGreater(Container(50).NumItems,0) | [$EXP[PP_LibCast] + !String.IsEmpty(ListItem.Cast)]'
            '</visible>' + MARK)
HOOK = re.compile(r'<onfocus condition="!String.IsEqual\(Container\(50\).ListItem.DBType,movie\)">SetProperty\(aeon.castpick,1,home\)'
                  r'</onfocus><onunfocus>ClearProperty\(aeon.castpick,home\)</onunfocus><!-- 0.57.6 person -->')


def read(name):
    with io.open(os.path.join(X, name), encoding='utf-8', newline='') as handle:
        return handle.read()


def write(name, text):
    with io.open(os.path.join(X, name), 'w', encoding='utf-8', newline='') as handle:
        handle.write(text)


def block_end(s, i):
    """index just past the </control> that closes the control opening at i"""
    depth = 0
    for t in re.finditer(r'<control[ >]|</control>', s[i:]):
        depth += 1 if t.group() != '</control>' else -1
        if depth == 0:
            return i + t.end()
    raise ValueError('unclosed control at %d' % i)


def undo(s):
    while True:                                   # the twins with their groups
        i = s.find(GROUP_TWIN)
        if i < 0:
            break
        s = s[:i] + s[block_end(s, i):]
    while True:                                   # Kodi's lists out of their groups
        i = s.find(GROUP_KODI)
        if i < 0:
            break
        j = block_end(s, i)
        s = s[:i] + s[i + len(GROUP_KODI):j - len('</control>')] + s[j:]
    return s.replace(VIS_KODI, '')


def twin(block):
    """Kodi's list block -> the helper's twin"""
    t = HOOK.sub('', block)
    t = t.replace(VIS_KODI, '')
    assert t.startswith(OPEN_KODI)
    return OPEN_TWIN + MARK + '<visible>$EXP[PP_LibCast]</visible>' + CONTENT + ONCLICK + t[len(OPEN_KODI):]


def main():
    s = undo(read('Includes_VideoInfo.xml'))
    assert s.count(OPEN_KODI) == 2, s.count(OPEN_KODI)
    out, pos = [], 0
    while True:
        i = s.find(OPEN_KODI, pos)
        if i < 0:
            break
        j = block_end(s, i)
        block = s[i:j]
        head = HOOK.search(block[:600])
        at = head.end() if head else len(OPEN_KODI)
        kodi = block[:at] + VIS_KODI + block[at:]
        out.append(s[pos:i])
        out.append(GROUP_KODI + kodi + '</control>' + GROUP_TWIN + twin(block) + '</control>')
        pos = j
    out.append(s[pos:])
    s = ''.join(out)
    assert s.count(OPEN_TWIN) == 2 and s.count('person,pick') == 2
    # the classic cast card hid itself while list 50 is empty: the twin inside it would never load
    i = s.index('<include name="VidInfo_CastRow">')
    j = s.index('<visible>', i)
    k = s.index('</visible>', j) + len('</visible>')
    assert s[j:k].startswith('<visible>Integer.IsGreater(Container(50).NumItems,0)'), s[j:k]
    s = s[:j] + CARD_VIS + s[k:].replace(MARK, '', 1 if s[k:].startswith(MARK) else 0)
    write('Includes_VideoInfo.xml', s)

    e = read('Expressions.xml')
    e = re.sub(r'\t<expression name="PP_LibCast">[^\n]*\n', '', e)
    e = e.replace('</includes>', '\t<expression name="PP_LibCast">%s</expression>%s\n</includes>' % (LIB, MARK))
    write('Expressions.xml', e)
    print('cast row twins written')


if __name__ == '__main__':
    main()
