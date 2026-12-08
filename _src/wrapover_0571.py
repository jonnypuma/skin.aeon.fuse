"""0.57.1 wrapover (with wrapart_0571): Kodi does not redraw an unfocused list item when a window property changes,
so FG_L_ArtPoster's fallback reached the Showcase's wrapped-around posters only once those items changed. Showcase
(wraplist 523, focus position 3, items 256 wide) draws its three items left of the focus at fixed places: x 527 / 271 /
15, y 272, 220 x 330. Over each of them, while that item's own poster is still empty and the list is not scrolling,
the poster helper 0.3.135 published for its DBID / DBType (aeon.sc<i>.*), with the card's shade and the unwatched dot
or the watched tick. Gone as soon as Kodi's own poster arrives. Repeatable."""
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')


def match(k, i):
    return ('[Integer.IsEqual(Window(Home).Property(aeon.sc%d.dbid),Container(523).ListItem(-%d).DBID) + '
            'String.IsEqual(Window(Home).Property(aeon.sc%d.type),Container(523).ListItem(-%d).DBType)]' % (i, k, i, k))


def var(k):
    vals = ''.join('\t\t<value condition="%s">$INFO[Window(Home).Property(aeon.sc%d.poster)]</value>\n' % (match(k, i), i) for i in range(1, 13))
    return '\t<variable name="FG_SC_Wrap%d">\n%s\t</variable>\n' % (k, vals)


def slot(k):
    x = 15 + 256 * (3 - k)
    anymatch = ' | '.join(match(k, i) for i in range(1, 13))
    L = 'Container(523).ListItem(-%d)' % k
    return ('<control type="group"><left>%d</left><top>272</top>'
            '<visible>String.IsEmpty(%s.Art(poster)) + !String.IsEmpty(%s.DBID) + [%s]</visible>'
            '<control type="image"><width>220</width><height>330</height><aspectratio scalediffuse="false">scale</aspectratio>'
            '<texture diffuse="fg/m220x330.png" background="true">$VAR[FG_SC_Wrap%d]</texture></control>'
            '<control type="image"><width>220</width><height>330</height><texture border="16" colordiffuse="66080a0e">fg/r16.png</texture></control>'
            '<control type="image"><left>175</left><top>7</top><width>38</width><height>38</height><texture colordiffuse="b3080a0e">fg/circle.png</texture>'
            '<visible>Integer.IsGreater(%s.PlayCount,0)</visible></control>'
            '<control type="image"><left>184</left><top>16</top><width>20</width><height>20</height><aspectratio>keep</aspectratio>'
            '<texture colordiffuse="e6ffffff">aeon/icons/check.png</texture><visible>Integer.IsGreater(%s.PlayCount,0)</visible></control>'
            '<control type="image"><left>188</left><top>20</top><width>12</width><height>12</height><texture colordiffuse="fg_mark">fg/circle.png</texture>'
            '<visible>!Integer.IsGreater(%s.PlayCount,0)</visible></control>'
            '</control>' % (x, L, L, anymatch, k, L, L, L))


def span(s, start):
    import re
    d = 0
    for m in re.finditer(r'<control\b|</control>', s[start:]):
        d += -1 if m.group(0) == '</control>' else 1
        if d == 0:
            return start + m.end()


def main():
    s = open(F, encoding='utf-8').read()
    if '<!-- wrapover -->' in s:
        print('already done')
        return
    a = s.index('\t<variable name="FG_L_ArtPoster">')
    s = s[:a] + ''.join(var(k) for k in (1, 2, 3)) + s[a:]
    a = s.index('<control type="wraplist" id="523">')
    b = span(s, a)
    over = ('\n\t\t\t<control type="group"><!-- wrapover --><visible>Control.IsVisible(523) + !Container(523).Scrolling</visible>%s</control>'
            % ''.join(slot(k) for k in (1, 2, 3)))
    s = s[:b] + over + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('ok')


if __name__ == '__main__':
    main()
