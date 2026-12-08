"""0.57.1 wrapart (user, 2026-12-06: "for the showcase view, the posters on the left are not loaded because they are
the last ones in the library list - can't we ... load 10-20 posters at the end of the library list as quickly as
possible"): FG_L_ArtPoster falls back, while an item's own poster is still empty, to the posters helper 0.3.135
(wrapart.py) publishes for Showcase's wrapped-around neighbours: Window(Home).Property(aeon.sc<i>.poster) for
i 1..12, when aeon.sc<i>.dbid / .type name the item (Integer.IsEqual: String.IsEqual against
Container(523).ListItem(-1).DBID came out false on Kodi 22 for equal ids). Repeatable."""
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
ANCHOR = '<value condition="!String.IsEmpty(ListItem.Art(tvshow.poster))">$INFO[ListItem.Art(tvshow.poster)]</value>'


def main():
    s = open(F, encoding='utf-8').read()
    a = s.index('<variable name="FG_L_ArtPoster">')
    b = s.index('</variable>', a)
    v = s[a:b]
    if 'aeon.sc1.poster' in v:
        print('already done')
        return
    add = ''.join('<value condition="Integer.IsEqual(Window(Home).Property(aeon.sc%d.dbid),ListItem.DBID) + '
                  'String.IsEqual(Window(Home).Property(aeon.sc%d.type),ListItem.DBType)">'
                  '$INFO[Window(Home).Property(aeon.sc%d.poster)]</value>\n\t\t' % (i, i, i) for i in range(1, 13))
    assert v.count(ANCHOR) == 1
    v = v.replace(ANCHOR, add + ANCHOR)
    open(F, 'w', encoding='utf-8', newline='').write(s[:a] + v + s[b:])
    print('ok')


if __name__ == '__main__':
    main()
