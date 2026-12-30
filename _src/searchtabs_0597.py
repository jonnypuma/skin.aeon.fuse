# -*- coding: utf-8 -*-
"""Home > Search in the Fused Glass looks (0.59.7): an empty row no longer blocks the way to the tabs.

Down on the menu item went straight into the row of the tab chosen last (9384 library, 9385 TMDb, 9386 YouTube). Kodi
gives an empty list no focus and puts it back on the menu, so with an empty YouTube row (the YouTube add-on finds nothing
without an API key of one's own) the tabs above the row could not be reached and the page stayed on YouTube. Now Down goes to
the row only when it holds something, else to its tab; Down on a tab with an empty row stays there.
Run it after fg_search.py (which writes the same for new pages). [--undo] puts the old form back. Safe to run again."""
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
UNDO = '--undo' in sys.argv
PAIRS = ((93831, 9384), (93832, 9385), (93833, 9386))
done = 0


def full(lst):
    return 'Integer.IsGreater(Container(%d).NumItems,0)' % lst


def swap(text, old, new):
    global done
    a, b = (new, old) if UNDO else (old, new)
    assert text.count(a) + text.count(b) == 1, (text.count(a), text.count(b), a[:120])
    done += text.count(a)
    return text.replace(a, b)


for name in ('Includes_Aeon_Home.xml', 'Includes_Fused.xml'):
    path = os.path.join(X, name)
    s = io.open(path, encoding='utf-8', newline='').read()
    t = s
    for tab, lst in PAIRS:
        if name == 'Includes_Aeon_Home.xml':
            # the menu item: <ondown condition="... aeon.searchtab ...">SetFocus(<row>)</ondown>
            m = re.search(r'<ondown condition="([^"]*aeon\.searchtab[^"]*?)( \+ Integer\.IsGreater\(Container\(%d\)\.NumItems,0\))?">SetFocus\(%d\)</ondown>' % (lst, lst), t)
            cond = m.group(1)
            t = swap(t, '<ondown condition="%s">SetFocus(%d)</ondown>' % (cond, lst),
                     '<ondown condition="%s + %s">SetFocus(%d)</ondown><ondown condition="%s + !%s">SetFocus(%d)</ondown>'
                     % (cond, full(lst), lst, cond, full(lst), tab))
        else:
            t = swap(t, '</onfocus><ondown>SetFocus(%d)</ondown>' % lst,
                     '</onfocus><ondown condition="%s">SetFocus(%d)</ondown><ondown condition="!%s">noop</ondown>' % (full(lst), lst, full(lst)))
    if t != s:
        ET.fromstring(t.encode('utf-8'))
        io.open(path, 'w', encoding='utf-8', newline='').write(t)
print('changed:', done or 'nothing')
