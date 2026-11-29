# -*- coding: utf-8 -*-
"""0.56.57 Aeon Live TV windows (user's canvas notes on Aeon Channels, Guide, Recordings, Timers and Search: "it's too
one-dimensional in color. Aeon uses different shades and black accents. Come up with a nicer palette for this window
that fits the Aeon style"). Every Aeon Live TV window drew its tabs, options, list and footer on the one ground grey.
Misc_PVRFrame now lays Aeon's shades under them (Aeon only; Aeon Glass keeps its glass), all from the palette's own
roles so every Aeon palette follows:
- x_deep: a near-black band behind the area tabs (to the rule under them), a black strip along the top of the content
  card (column heads / time ruler) and a black band for the programme line under the list;
- x_column: a darker band behind the sort / filter row and a darker column behind the channel numbers and logos
  (Guide: the channel column; Timers: the day column);
- x_surface: the content card, 120..1800 (flush with the focus bars), 246..900 (Search: to 1040, no footer band).
Radio windows follow their TV twins. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')
MARK = '<!-- 0.56.57 aeonpvrshade -->'
W = 'common/white.png'
CH = 'Window.IsActive(tvchannels) | Window.IsActive(radiochannels)'
GD = 'Window.IsActive(tvguide) | Window.IsActive(radioguide)'
RC = 'Window.IsActive(tvrecordings) | Window.IsActive(radiorecordings)'
TM = 'Window.IsActive(tvtimers) | Window.IsActive(radiotimers) | Window.IsActive(tvtimerrules) | Window.IsActive(radiotimerrules)'
SR = 'Window.IsActive(tvsearch) | Window.IsActive(radiosearch)'


def img(l, t, w, h, col, vis=None):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture colordiffuse="%s">%s</texture>%s</control>' % (l, t, w, h, col, W, v))


def layers():
    o = ['<control type="group">' + MARK + '<visible>!Skin.HasSetting(aeon.vglass)</visible>']
    o.append(img(0, 120, 1920, 63, 'x_deep'))                                    # behind the tabs
    o.append(img(120, 184, 1680, 56, 'x_column'))                                # sort / filter row
    o.append(img(120, 246, 1680, 654, 'x_surface', '!' + '[%s]' % SR))         # the card
    o.append(img(120, 246, 1680, 794, 'x_surface', SR))                         # Search: taller, no footer
    o.append(img(120, 246, 1680, 46, 'x_deep', '[%s] | [%s] | [%s]' % (CH, GD, TM)))   # column heads / rulers
    o.append(img(120, 292, 52, 608, 'x_column', CH))                            # channel numbers
    o.append(img(120, 292, 300, 608, 'x_column', GD))                           # guide channel column
    o.append(img(120, 292, 180, 608, 'x_column', TM))                           # timer days
    o.append(img(120, 916, 1680, 100, 'x_deep', '[%s] | [%s] | [%s]' % (CH, GD, TM)))   # programme line / buttons
    o.append('</control>')
    return ''.join(o)


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index('<include name="Misc_PVRFrame">')
    k = s.index('<include>AG_Background</include>', i) + len('<include>AG_Background</include>')
    s = s[:k] + '\n\t\t\t' + layers() + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('aeonpvrshade: Includes_Misc.xml')


if __name__ == '__main__':
    main()
