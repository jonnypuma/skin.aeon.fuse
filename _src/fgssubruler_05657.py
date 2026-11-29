# -*- coding: utf-8 -*-
"""0.56.57 Fusion OSD subtitle settings (user: "add an inline offset ruler to fusion's subtitles tab, make it look like
audio with a row for language underneath"). The subtitles tab now matches the audio tab:
- the offset card (name, value in the accent, -0.5 .. +0.5 s ruler, marker) shows on both tabs; the helper already
  feeds the subtitle delay into aeon.off.* on this tab;
- the subtitle cards (panel 9310, two rows of three with a SUBTITLES / count header) become one row under the card
  (list 9311's place: 1065,456, 80 high, scrolls sideways), with the same divider line under it; the header goes;
- the settings list moves to the audio tab's place (FGS_OsdAreaAudio) and FGS_OsdAreaFull no longer also matches
  the subtitles tab;
- Up from the list reaches the cards (the tab when there are none), Up from the cards the tab.
Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
MARK = '<!-- 0.56.57 fgssubruler -->'
CARD_OLD = ('<control type="group"><visible>Window.IsActive(osdaudiosettings)</visible><control type="image"><left>1041</left>'
            '<top>192</top><width>759</width><height>250</height>')
CARD_NEW = ('<control type="group">' + MARK + '<visible>Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)</visible>'
            '<control type="image"><left>1041</left><top>192</top><width>759</width><height>250</height>')
AREA_OLD = ('<include condition="Window.IsActive(osdaudiosettings)">FGS_OsdAreaAudio</include>'
            '<include condition="Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaOffset</include>'
            '<include condition="!Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaFull</include>')
AREA_NEW = ('<include condition="Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaAudio</include>'
            '<include condition="!Window.IsActive(osdaudiosettings) + !Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaFull</include>')
UP_OLD = '<onup condition="Window.IsActive(osdsubtitlesettings)">9310</onup>'
UP_NEW = ('<onup condition="Window.IsActive(osdsubtitlesettings) + Integer.IsGreater(Container(9310).NumItems,0)">9310</onup>'
          '<onup condition="Window.IsActive(osdsubtitlesettings) + !Integer.IsGreater(Container(9310).NumItems,0)">9102</onup>')
LINE = '<control type="image"><left>1041</left><top>546</top><width>759</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>'


RING_OLD = '<visible>!String.IsEmpty(ListItem.Property(aeon.current))</visible>'
RING = {'9310': '<visible>String.IsEqual(ListItem.Property(index),Window(Home).Property(aeon.strm.sub))</visible>',
        '9311': '<visible>String.IsEqual(ListItem.Property(index),Window(Home).Property(aeon.strm.aud))</visible>'}
EXTRA = re.compile(r'&amp;move=\d+(?:&amp;k=\$INFO\[Window\(Home\)\.Property\(aeon\.strm\.key\)\])?</content>')


def rows(s):
    """both card rows ring and open on the stream in use (helper 0.3.129: aeon.strm.aud / aeon.strm.sub, the service
    moves the row there when a tab opens or the stream changes; Kodi does not rerun the plugin when the dialog
    opens, so the plugin's own aeon.current mark goes stale). An earlier step put &move= / &k= in the paths: out."""
    i = s.index('<include name="FGS_SettingsPanel">')
    for cid in ('9310', '9311'):
        k = s.index('id="%s"' % cid, i)
        c = s.index('</content>', k) + len('</content>')
        seg = s[k:c]
        new = EXTRA.sub('</content>', seg).replace(RING_OLD, RING[cid])
        if new.count(RING[cid]) != 4:
            raise SystemExit('fgssubruler: ring in %s: %d' % (cid, new.count(RING[cid])))
        s = s[:k] + new + s[c:]
    return s


def main():
    s = io.open(P, encoding='utf-8').read()
    t = rows(s)
    if t != s:
        s = t
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
        print('fgssubruler: rows ring the stream in use')
    if MARK in s:
        return
    i = s.index('<include name="FGS_SettingsPanel">')
    j = s.index('<control type="grouplist" id="9000">', i)
    b = s[i:j]
    for old, new in ((CARD_OLD, CARD_NEW), (AREA_OLD, AREA_NEW), (UP_OLD, UP_NEW)):
        if b.count(old) != 1:
            raise SystemExit('fgssubruler: %d x %r' % (b.count(old), old[:70]))
        b = b.replace(old, new)
    # the subtitle group: header labels out, panel -> one sideways row, divider under it
    g = b.index('<control type="group"><visible>Window.IsActive(osdsubtitlesettings)</visible>')
    k = b.index('<control type="panel" id="9310">', g)
    head = b[g:k]
    head2 = re.sub(r'<control type="label">(?:(?!</control>).)*?</control>', '', head, flags=re.S)
    if head2.count('<control type="label">') or head.count('<control type="label">') != 2:
        raise SystemExit('fgssubruler: header labels %d' % head.count('<control type="label">'))
    e = b.index('</content></control>', k) + len('</content></control>')
    p = b[k:e]
    p = p.replace('<control type="panel" id="9310"><left>1065</left><top>230</top><width>735</width><height>206</height><orientation>vertical</orientation>',
                  '<control type="list" id="9310"><left>1065</left><top>456</top><width>735</width><height>80</height><orientation>horizontal</orientation>')
    p = p.replace('<itemlayout width="242" height="103">', '<itemlayout width="242" height="80">')
    p = p.replace('<focusedlayout width="242" height="103">', '<focusedlayout width="242" height="80">')
    if '<control type="list" id="9310">' not in p or 'height="103"' in p:
        raise SystemExit('fgssubruler: panel not converted')
    b = b[:g] + head2 + p + LINE + b[e:]
    s = s[:i] + b + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgssubruler: Includes_FGSWin.xml')


if __name__ == '__main__':
    main()
