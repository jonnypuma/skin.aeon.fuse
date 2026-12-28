# -*- coding: utf-8 -*-
"""0.59.1 Search in Aeon and Aeon Glass (Fused Glass and Fusion have their own pages, not touched).
Was: one rounded field that opened Kodi's keyboard over the whole page, so nothing could be seen while typing.
Now, square and flush: the keys stand on the page (left), every key updates the results (right):
- field (OK = Kodi's own keyboard, for any other letter), a-z 0-9, Space / Delete / Clear, "Also search";
- films, TV shows, albums and artists in four rows, each with its count and the focused title in the head band;
- while the field is empty: the recent searches, one OK away.
The query lives in Window(Home).Property(aeon.q), as in the Fused pages; the paths stay in Includes_Search.xml.
Writes 1080i/Includes_AeonSearch.xml; changes Includes_Search.xml, Custom_1150_Search.xml, Includes.xml. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
W = 'common/white.png'
L, T, LW = 120, 168, 600                      # left block
RX, RW = 740, 1060                            # results: 740..1800
Q = 'Window(Home).Property(aeon.q)'
HASQ = '!String.IsEmpty(%s)' % Q
DEEP, BODY, KEY = '$VAR[AeonS_Deep]', '$VAR[AeonS_Body]', '$VAR[AeonS_Key]'
INK, INK2, INK3 = '$VAR[AG_Ink]', '$VAR[AG_Ink2]', '$VAR[AG_Ink3]'
ON = '$VAR[Aeon_OnBarInk]'
ROWS = [('9101', '$LOCALIZE[342]', '$VAR[Search_PathMovies]', 'videos', '$INFO[ListItem.Art(poster)]', 116, 174, '$INFO[Container(9101).ListItem.Label]$INFO[Container(9101).ListItem.Year,  ·  ,]'),
        ('9102', '$LOCALIZE[20343]', '$VAR[Search_PathTV]', 'videos', '$INFO[ListItem.Art(poster)]', 116, 174, '$INFO[Container(9102).ListItem.Label]$INFO[Container(9102).ListItem.Year,  ·  ,]'),
        ('9103', '$LOCALIZE[132]', '$VAR[Search_PathAlbums]', 'music', '$INFO[ListItem.Art(thumb)]', 109, 109, '$INFO[Container(9103).ListItem.Label]$INFO[Container(9103).ListItem.Artist,  ·  ,]'),
        ('9104', '$LOCALIZE[133]', '$VAR[Search_PathArtists]', 'music', '$INFO[ListItem.Art(thumb)]', 109, 109, '$INFO[Container(9104).ListItem.Label]')]
HEAD, PAD = 44, 14


def c(kind, l, t, w, h, body='', cid=None):
    return ('<control type="%s"%s><left>%s</left><top>%s</top><width>%s</width><height>%s</height>%s</control>'
            % (kind, ' id="%s"' % cid if cid else '', l, t, w, h, body))


def img(l, t, w, h, col, extra=''):
    return c('image', l, t, w, h, '<texture colordiffuse="%s">%s</texture>%s' % (col, W, extra))


def lab(l, t, w, h, font, col, text, align='left', extra=''):
    return c('label', l, t, w, h, '<align>%s</align><aligny>center</aligny><font>%s</font><textcolor>%s</textcolor><selectedcolor>%s</selectedcolor><label>%s</label>%s'
             % (align, font, col, col, text, extra))


def vis(cond):
    return '<visible>%s</visible>' % cond


def bar(l, t, w, h, cid):
    """the focus bar of the look: white in Aeon, frosted in Aeon Glass"""
    return c('image', l, t, w, h, '<texture border="10" colordiffuse="$VAR[Epg_FocCol]">$VAR[Epg_FocTex]</texture>' + vis('Control.HasFocus(%s)' % cid))


def n(cid):
    return 'Integer.IsGreater(Container(%s).NumItems,0)' % cid


def go(tag, ids, last=''):
    """to the first of these lists that holds something"""
    out, before = '', []
    for i in ids:
        out += '<%s condition="%s">%s</%s>' % (tag, ' + '.join(before + [n(i)]), i, tag)
        before.append('!' + n(i))
    return out + ('<%s>%s</%s>' % (tag, last, tag) if last else '')


TO_RESULTS = ('<onright condition="String.IsEmpty(%s)">9140</onright>' % Q + go('onright', ['9101', '9102', '9103', '9104']))


def button(l, t, w, h, cid, label, click, nav, extra='', align='center', off=0):
    return ('<control type="button" id="%s"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><label>%s</label><font>ui_24_semibold</font>'
            '<align>%s</align><aligny>center</aligny><textoffsetx>%d</textoffsetx><textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><disabledcolor>$VAR[AG_Disabled]</disabledcolor>'
            '<include>FG_SubNavFocus</include><texturenofocus colordiffuse="%s">%s</texturenofocus>%s%s%s</control>'
            % (cid, l, t, w, h, label, align, off, INK, ON, KEY, W, ''.join('<onclick>%s</onclick>' % x for x in click), nav, extra))


def keys():
    o = [img(L, T, LW, 640, BODY), img(L, T, LW, 79, DEEP)]
    # the field: OK opens Kodi's own keyboard
    o.append(bar(L, T, LW, 79, 9130))
    o.append('<control type="button" id="9130"><left>%d</left><top>%d</top><width>%d</width><height>79</height><label>$VAR[AeonS_Field]</label><font>ui_28_semibold</font>'
             '<textoffsetx>84</textoffsetx><aligny>center</aligny><textcolor>%s</textcolor><focusedcolor>%s</focusedcolor><texturefocus /><texturenofocus />'
             '<onclick>RunScript(script.aeon.helper,searchkey,kodi)</onclick><onup>noop</onup><ondown>9120</ondown><onleft>noop</onleft>%s</control>' % (L, T, LW, INK, ON, TO_RESULTS))
    o.append(c('image', L + 28, T + 22, 36, 36, '<aspectratio>keep</aspectratio><texture colordiffuse="$VAR[AeonS_Glass]">aeon/icons/search.png</texture>'))
    cell = img(0, 0, 99, 79, KEY)
    letter = lambda col: lab(0, 0, 99, 79, 'ui_28_semibold', col, '$INFO[ListItem.Label]', 'center')
    items = ''.join('<item><label>%s</label><onclick>SetProperty(aeon.q,"$INFO[%s]%s",home)</onclick></item>' % (ch if ch.isalpha() else '$NUMBER[%s]' % ch, Q, ch)
                    for ch in 'abcdefghijklmnopqrstuvwxyz1234567890')
    o.append('<control type="panel" id="9120"><left>%d</left><top>%d</top><width>600</width><height>480</height><orientation>vertical</orientation><scrolltime>0</scrolltime>'
             '<onup>9130</onup><ondown>9121</ondown><onleft>noop</onleft>%s' % (L, T + 80, TO_RESULTS) +
             '<itemlayout width="100" height="80">%s%s</itemlayout>' % (cell, letter(INK)) +
             '<focusedlayout width="100" height="80">%s%s<control type="group">%s%s</control><control type="group">%s%s</control></focusedlayout>'
             % (cell, bar(0, 0, 99, 79, 9120), vis('Control.HasFocus(9120)'), letter(ON), vis('!Control.HasFocus(9120)'), letter(INK)) +
             '<content>%s</content></control>' % items)
    # Space / Delete / Clear
    o.append('<control type="group" id="9121">')
    fn = [('9122', '$LOCALIZE[20182]', 'RunScript(script.aeon.helper,searchkey,space)'), ('9123', '$LOCALIZE[117]', 'RunScript(script.aeon.helper,searchkey,del)'),
          ('9124', '$LOCALIZE[192]', 'ClearProperty(aeon.q,home)')]
    for i, (cid, label, click) in enumerate(fn):
        nav = '<onup>9120</onup><ondown condition="%s">9125</ondown>' % HASQ + '<onleft>%s</onleft>' % ('noop' if i == 0 else fn[i - 1][0])
        nav += TO_RESULTS if i == 2 else '<onright>%s</onright>' % fn[i + 1][0]
        o.append(button(L + 200 * i, T + 560, 199, 79, cid, label, [click], nav))
    o.append('</control>')
    # the same words elsewhere: dimmed until something is typed
    top = T + 646
    o.append(img(L, top, LW, 226, BODY) + img(L, top, LW, HEAD, DEEP) + lab(L + 24, top, LW - 48, HEAD, 'cap_20', INK2, '[UPPERCASE]$ADDON[skin.aeon.fuse 32520][/UPPERCASE]'))
    o.append('<control type="group" id="9125">')
    more = [('9126', '$ADDON[skin.aeon.fuse 32522]', 'ActivateWindow(Videos,"plugin://script.aeon.helper/?info=searchlib&amp;type=people&amp;q=$INFO[%s]",return)' % Q, ''),
            ('9127', '$ADDON[skin.aeon.fuse 32521]', 'ActivateWindow(Videos,"plugin://plugin.video.themoviedb.helper/?info=search&amp;tmdb_type=movie&amp;query=$INFO[%s]",return)' % Q, 'plugin.video.themoviedb.helper'),
            ('9128', 'YouTube', 'ActivateWindow(Videos,"plugin://plugin.video.youtube/kodion/search/query/?q=$INFO[%s]",return)' % Q, 'plugin.video.youtube')]
    for i, (cid, label, click, addon) in enumerate(more):
        nav = '<onup>%s</onup><ondown>%s</ondown><onleft>noop</onleft>' % ('9121' if i == 0 else more[i - 1][0], 'noop' if i == 2 else more[i + 1][0]) + TO_RESULTS
        on = '<enable>%s%s</enable>' % (HASQ, ' + System.HasAddon(%s)' % addon if addon else '')
        o.append(button(L, top + HEAD + 61 * i, LW, 60, cid, label, [click], nav, on, 'left', 24))
    o.append('</control>')
    return o


def poster(w, h, art, focus, cid):
    col = 'ffffffff' if focus else '$VAR[AG_ArtDim]'
    o = ''
    if focus:
        o += c('image', -4, -4, w + 8, h + 8, '<texture colordiffuse="$VAR[AG_Accent]">%s</texture>%s' % (W, vis('Control.HasFocus(%s)' % cid)))
    o += img(0, 0, w, h, '$VAR[AG_Raised]')
    o += c('textbox', 4, (h - 85) // 2, w - 8, 85, '<align>center</align><aligny>center</aligny><font>un_hm_cap_14</font><textcolor>%s</textcolor><label>$INFO[ListItem.Label]</label>' % INK2)
    o += c('image', 0, 0, w, h, '<aspectratio>scale</aspectratio><fadetime>120</fadetime><texture background="true" colordiffuse="%s">%s</texture>' % (col, art))
    if cid in ('9101', '9102'):
        o += '<include>AG_WatchedMarkers</include>'
    return '<control type="group"><left>24</left><top>%d</top><width>%d</width><height>%d</height>%s</control>' % (PAD, w, h, o)


def results():
    o = ['<control type="group">%s' % vis(HASQ)]
    top = T
    ids = [r[0] for r in ROWS]
    for i, (cid, title, path, target, art, w, h, detail) in enumerate(ROWS):
        lh = h + 2 * PAD
        o.append(img(RX, top, RW, HEAD + lh, BODY) + img(RX, top, RW, HEAD, DEEP))
        o.append('<control type="grouplist"><left>%d</left><top>%d</top><width>500</width><height>%d</height><orientation>horizontal</orientation><itemgap>14</itemgap><usecontrolcoords>true</usecontrolcoords>' % (RX + 24, top, HEAD))
        o.append('<control type="label"><width>auto</width><height>%d</height><aligny>center</aligny><font>cap_20</font><textcolor>%s</textcolor><label>[UPPERCASE]%s[/UPPERCASE]</label></control>' % (HEAD, INK, title))
        for text, cond in (('$VAR[Search_N%s]' % cid, n(cid)),
                           ('$LOCALIZE[31238]', '!%s + !Container(%s).IsUpdating + $EXP[Search_HasEncoded]' % (n(cid), cid)),
                           ('$LOCALIZE[31239]', '!%s + [Container(%s).IsUpdating | !$EXP[Search_HasEncoded]]' % (n(cid), cid))):
            o.append('<control type="label"><width>auto</width><height>%d</height><aligny>center</aligny><font>small_20</font><textcolor>%s</textcolor><label>%s</label>%s</control>' % (HEAD, INK3, text, vis(cond)))
        o.append('</control>')
        o.append(lab(RX + 420, top, RW - 444, HEAD, 'un_small_20_semibold', INK, detail, 'right', vis('Control.HasFocus(%s)' % cid)))
        up = go('onup', ids[:i][::-1], '9130')
        down = go('ondown', ids[i + 1:], 'noop')
        o.append('<control type="list" id="%s"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><orientation>horizontal</orientation>' % (cid, RX, top + HEAD, RW, lh) +
                 up + down + '<onleft>9120</onleft><onright>noop</onright><onback>9120</onback><scrolltime tween="cubic" easing="out">200</scrolltime><preloaditems>2</preloaditems>' +
                 '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s</focusedlayout>'
                 % (w + 20, lh, poster(w, h, art, False, cid), w + 20, lh, poster(w, h, art, True, cid)) +
                 '<content target="%s" limit="30">%s</content></control>' % (target, path))
        top += HEAD + lh + 6
    assert top - 6 == 1040, top
    o.append('</control>')
    return o


def recent():
    has = 'Integer.IsGreater(Window(Home).Property(aeon.search.count),0)'
    o = ['<control type="group">%s' % vis('String.IsEmpty(%s)' % Q)]
    o.append('<control type="group">%s' % vis(has))
    o.append(img(RX, T, RW, HEAD, DEEP) + lab(RX + 24, T, RW - 48, HEAD, 'cap_20', INK, '[UPPERCASE]$ADDON[skin.aeon.fuse 32406][/UPPERCASE]'))
    row = lambda ink: lab(24, 0, RW - 48, 65, 'un_lb_ui_24_bold' if ink == ON else 'un_ui_22', ink, '$INFO[ListItem.Label]')
    cell = img(0, 0, RW, 65, KEY)
    items = ''.join('<item><label>$INFO[Window(Home).Property(aeon.search.%d)]</label><onclick>SetProperty(aeon.q,$ESCINFO[Window(Home).Property(aeon.search.%d)],home)</onclick><onclick>SetFocus(9120)</onclick>'
                    '<visible>!String.IsEmpty(Window(Home).Property(aeon.search.%d))</visible></item>' % (i, i, i) for i in range(1, 9))
    o.append('<control type="list" id="9140"><left>%d</left><top>%d</top><width>%d</width><height>528</height><orientation>vertical</orientation><scrolltime>150</scrolltime>' % (RX, T + HEAD, RW) +
             '<onup>9130</onup><ondown>noop</ondown><onleft>9120</onleft><onright>noop</onright><onback>9120</onback>'
             '<itemlayout width="%d" height="66">%s%s</itemlayout>' % (RW, cell, row(INK2)) +
             '<focusedlayout width="%d" height="66">%s%s<control type="group">%s%s</control><control type="group">%s%s</control></focusedlayout>'
             % (RW, cell, bar(0, 0, RW, 65, 9140), vis('Control.HasFocus(9140)'), row(ON), vis('!Control.HasFocus(9140)'), row(INK2)) +
             '<content>%s</content></control></control>' % items)
    for top, cond in ((T + 610, has), (T, '!' + has)):
        o.append('<control type="group">%s%s%s%s</control>' % (vis(cond), img(RX, top, RW, 92, BODY),
                 lab(RX + 24, top + 12, RW - 48, 34, 'small_20_semibold', INK, '$ADDON[skin.aeon.fuse 32926]'),
                 lab(RX + 24, top + 46, RW - 48, 34, 'small_20', INK2, '$LOCALIZE[31242]')))
    o.append('</control>')
    return o


def variables():
    glass = 'Skin.HasSetting(aeon.vglass)'
    return ['<variable name="AeonS_Deep"><value condition="%s">b3000000</value><value>x_deep</value></variable>' % glass,
            '<variable name="AeonS_Body"><value condition="%s">73000000</value><value>x_surface</value></variable>' % glass,
            '<variable name="AeonS_Key"><value condition="%s">17ffffff</value><value>x_raised</value></variable>' % glass,
            '<variable name="AeonS_Glass"><value condition="Control.HasFocus(9130)">%s</value><value>%s</value></variable>' % (ON, INK),
            # the hint takes the bar's ink while the field is focused: dim white is lost on Aeon's white bar
            '<variable name="AeonS_Field"><value condition="%s">$INFO[%s]|</value><value condition="Control.HasFocus(9130)">$LOCALIZE[31240]</value><value>[COLOR 80ffffff]$LOCALIZE[31240][/COLOR]</value></variable>' % (HASQ, Q)]


def window():
    return (['<include name="AeonSearch_Window">',
             '<control type="list" id="9710"><left>-20</left><top>-20</top><width>1</width><height>1</height><itemlayout width="1" height="1" /><focusedlayout width="1" height="1" /><content target="programs">$VAR[Search_EncoderPath]</content></control>',
             '<control type="button" id="9099"><left>-100</left><top>-100</top><width>1</width><height>1</height><texturefocus /><texturenofocus /><onfocus>SetFocus(9120)</onfocus><visible allowhiddenfocus="true">false</visible></control>',
             '<include>AG_Background</include>',
             '<include content="AG_TopBar"><param name="title" value="$LOCALIZE[137]"/><param name="rule" value="false"/></include>'] +
            keys() + results() + recent() + ['</include>'])


def load(name):
    return io.open(os.path.join(D, name), encoding='utf-8').read()


def save(name, text):
    p = os.path.join(D, name)
    if os.path.exists(p) and io.open(p, encoding='utf-8').read() == text:
        return
    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
    print('aeonsearch:', name)


def main():
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<!-- 0.59.1: written by _src/aeonsearch_0591.py -->', '<includes>']
    o += ['\t' + x for x in variables() + window()] + ['</includes>']
    save('Includes_AeonSearch.xml', '\n'.join(o) + '\n')
    s = load('Includes_Search.xml')
    s = s.replace('<expression name="Search_HasQuery">!String.IsEmpty(Control.GetLabel(9001).index(1))</expression>', '<expression name="Search_HasQuery">%s</expression>' % HASQ)
    s = s.replace('$ESCINFO[Control.GetLabel(9001).index(1)]', '$ESCINFO[%s]' % Q)
    s = s.replace('The query is the text of edit control 9001: $INFO[Control.GetLabel(9001).index(1)]. Paths are empty', 'The query is Window(Home).Property(aeon.q) (0.59.1; the page is _src/aeonsearch_0591.py). Paths are empty')
    s = s.replace('Ids: 9001 edit, 9101 movies', 'Ids: 9120 keys, 9130 field, 9140 recent searches, 9101 movies')
    for name in ('Search_RowHeader', 'Search_Row', 'Search_ArtistRow', 'Search_Query', 'Search_Results', 'Search_WindowClassic'):
        s = re.sub(r'(?:\t<!--(?:(?!-->).)*-->\n)?\t<include name="%s">.*?\n\t</include>\n' % name, '', s, flags=re.S)
    s = re.sub(r'\t<!-- =+ constants -->\n(?:\t<constant name="search_[^\n]*\n)+\n?', '', s)
    s = re.sub(r'\t<!-- =+ (?:pieces|layout) -->\n', '', s)
    save('Includes_Search.xml', re.sub(r'\n{3,}', '\n\n', s))
    s = load('Custom_1150_Search.xml')
    s = s.replace('<include condition="!Skin.HasSetting(aeon.fglass)">Search_WindowClassic</include>', '<include condition="!Skin.HasSetting(aeon.fglass)">AeonSearch_Window</include>')
    s = s.replace('<onload condition="Skin.HasSetting(aeon.fglass) + String.IsEmpty(Window(Home).Property(aeon.q.keep))">', '<onload condition="String.IsEmpty(Window(Home).Property(aeon.q.keep))">')
    if '\tFlow: the window' in s:
        a = s.index('\tFlow: the window')
        s = s[:a] + ('\tFlow: the keys stand on the page, every key updates the results (library only). Right walks to the results, Left / Back\n'
                 '\treturns to the keys. OK on a result does Kodi\'s normal action. The query is Window(Home).Property(aeon.q).\n') + s[s.index('-->', a):]
    s = s.replace('<!-- Fused Glass (0.42.0): the query lives in aeon.q;', '<!-- the query lives in aeon.q (Fused Glass 0.42.0, every look 0.59.1);')
    save('Custom_1150_Search.xml', s)
    s = load('Includes.xml')
    if 'Includes_AeonSearch.xml' not in s:
        old = '<include file="Includes_Search.xml"/>\n'
        assert s.count(old) == 1
        save('Includes.xml', s.replace(old, old + '\t<include file="Includes_AeonSearch.xml"/>\n'))


if __name__ == '__main__':
    main()
