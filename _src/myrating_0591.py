# -*- coding: utf-8 -*-
"""0.59.1 Your own ratings outside the information page (the user, 2026-12-27: "Your own ratings: the new rating card
saves them, but only the information page shows them. They could also appear as a star on posters, a sort order and a
Home row of your highest rated. You could also rate the song that is playing").

- Includes_MyStar.xml: MyStar_S / _M / _L, a gold star and the number in the poster's bottom left corner: a square block
  flush with the corner in Aeon and Aeon Glass, a pill inside it in Fused Glass and Fusion. Only titles with a rating of
  yours show it. Placed at the end of every list item that draws a poster at least 82 px wide (POSTER below), found by
  the picture's texture, so a new view gets it when this script runs again. Not on the information page's rows.
- Settings row 9896 "My rating on posters" on the Libraries page after Watched markers (aeon.mystar.off = off).
- playlists/aeon_*_myrating.xsp and their entries in the picker of the Home lists (shortcuts/...config.json). The sort
  order "My rating" is Kodi's own and is in every look's sort list already.
- Music controls: button 70058, a star, after Album: RunScript(rate,song) opens the rating card for the song playing.
  Library songs only, like Album. The rating given is kept in Window(Home) aeon.song.mine / .mineid, as Kodi's
  MusicPlayer.UserRating stays the old one until the song plays again.
Order: strings_0591_mystar.py, ratecard_0590.py (window), myrating_0591.py, changedmarks_0573.py, ok_only.py,
press_0582.py. Repeatable."""
import glob
import io
import json
import os
import re
import sys
import xml.parsers.expat

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.dirname(HERE)
D = os.path.join(SKIN, '1080i')
sys.path.insert(0, HERE)
import settings_rows as sr                      # noqa: E402

ROW, AFTER, TOGGLE, LIST = 9896, 9521, 9538, 9777
S_SONG, S_ROW, H_ROW = 32934, 32935, 32936
GOLD = 'fff2c94c'
STAR = 'aeon/icons/star.png'
OFF = 'aeon.mystar.off'
POSTER = re.compile(r'\$VAR\[(Aeon_Poster|FG_L_ArtPoster|Aeon_H_StripArt|CustomRow_PosterArt|Aeon_FlixSeasonPoster)\]|ListItem\.Art\(poster\)')
# the large poster beside a list whose rows have none (films and shows only: a season's or episode's rating is its own)
SQUARE = re.compile(r'\$VAR\[Aeon_H_StripArtSq\]')      # the square tiles crop the poster; albums and artists use them too: films and shows only
BESIDE = re.compile(r'(Aeon_(510|V522|V524|V527)_ViewAeon|FG_V(510|522|524|527)_View)$')
BPOSTER = re.compile(r'\$VAR\[(Aeon_Poster|Aeon_H_StripArt|FG_L\d+_Poster)\]|\$INFO\[ListItem\.Art\(poster\)\]')
TITLE = '[String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow)]'
SKIP = ('Includes_VideoInfo.xml',)              # the information page's own rows stay as they are
SKIP_INC = ('Aeon_H_Stack', 'FG_PlannerWeek')   # too small / not library titles
TAG = '<!--mystar-->'
FG = '$EXP[Aeon_FGlass]'
LINE = '$EXP[Aeon_ProgressOn] + !$EXP[Aeon_FGlass]'


def rd(p):
    return io.open(p, encoding='utf-8').read()


def wr(p, t):
    if not os.path.exists(p) or rd(p) != t:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        return True
    return False


# ------------------------------------------------------------------ the star
#        height, inset (fused), radius, star, pad, gap, digit width, font
SIZES = {'S': (24, 5, 12, 14, 6, 4, 10, 'lb_cap_16'),
         'M': (32, 8, 16, 18, 9, 6, 12, 'lb_small_20_bold'),
         'L': (44, 14, 22, 26, 13, 8, 17, 'lb_ui_28_bold')}


def star(size, fused):
    h, inset, r, s, pad, gap, dig, font = SIZES[size]
    if not fused and size == 'M':
        h = 30
    x = inset if fused else 0
    o = []
    for ten in (False, True):
        w = pad + s + gap + dig * (2 if ten else 1) + pad + (2 if ten else 0)
        cond = '%sString.IsEqual(ListItem.UserRating,10)' % ('' if ten else '!')
        tex = ('<texture border="%d" colordiffuse="d90b0c10">fg/r%d.png</texture>' % (r, r) if fused else
               '<texture colordiffuse="e60d0d0d">common/white.png</texture>')
        o.append('\t\t\t\t<control type="image"><left>%d</left><bottom>%d</bottom><width>%d</width><height>%d</height>%s<visible>%s</visible></control>'
                 % (x, x, w, h, tex, cond))
    o.append('\t\t\t\t<control type="image"><left>%d</left><bottom>%d</bottom><width>%d</width><height>%d</height><aspectratio>keep</aspectratio>'
             '<texture colordiffuse="%s">%s</texture></control>' % (x + pad, x + (h - s) // 2, s, s, GOLD, STAR))
    o.append('\t\t\t\t<control type="label"><left>%d</left><bottom>%d</bottom><width>60</width><height>%d</height><aligny>center</aligny><font>%s</font>'
             '<textcolor>ffffffff</textcolor><selectedcolor>ffffffff</selectedcolor><label>$INFO[ListItem.UserRating]</label></control>'
             % (x + pad + s + gap, x, h, font))
    return '\n'.join(o)


def includes():
    o = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- GENERATED by _src/myrating_0591.py: your own rating, a star and a number in the corner of a poster. -->', '<includes>']
    for size in 'SML':
        for fused in (False, True):
            o += ['\t<include name="MyStar_%s_%s">' % (size, 'FG' if fused else 'Aeon'), star(size, fused).replace('\t\t\t\t', '\t\t'), '\t</include>']
        #  Aeon's progress line is 6 px at the poster's foot: the block stands on it
        o += ['\t<include name="MyStar_%s">' % size, '\t\t<param name="visible">true</param>', '\t\t<definition>',
              '\t\t\t<control type="group"><left>$PARAM[x]</left><top>$PARAM[y]</top><width>$PARAM[w]</width><height>$PARAM[h]</height>',
              '\t\t\t\t<visible>!String.IsEmpty(ListItem.UserRating) + !Skin.HasSetting(%s) + [$PARAM[visible]]</visible>' % OFF,
              '\t\t\t\t<include condition="%s">MyStar_%s_FG</include>' % (FG, size),
              '\t\t\t\t<include condition="!%s">MyStar_%s_Aeon</include>' % (FG, size),
              '\t\t\t\t<animation effect="slide" start="0,0" end="0,-6" time="0" condition="%s">Conditional</animation>' % LINE,
              '\t\t\t</control>', '\t\t</definition>', '\t</include>']
    wr(os.path.join(D, 'Includes_MyStar.xml'), '\n'.join(o) + '\n</includes>\n')
    p = os.path.join(D, 'Includes.xml')
    t = rd(p)
    if 'Includes_MyStar.xml' not in t:
        wr(p, t.replace('\t<include file="Includes_Rate.xml"/>\n', '\t<include file="Includes_Rate.xml"/>\n\t<include file="Includes_MyStar.xml"/>\n', 1))


# ------------------------------------------------------------------ on the posters
class Node(object):
    __slots__ = ('tag', 'attr', 'start', 'end', 'close', 'kids', 'up', 'text')


def tree(raw):
    """the file's elements with their byte positions"""
    p = xml.parsers.expat.ParserCreate()
    root = Node()
    root.tag, root.kids, root.up, root.attr, root.text = '', [], None, {}, ''
    cur = [root]

    def start(tag, attr):
        n = Node()
        n.tag, n.attr, n.kids, n.up, n.text, n.start, n.close, n.end = tag, attr, [], cur[0], '', p.CurrentByteIndex, None, None
        cur[0].kids.append(n)
        cur[0] = n

    def end(tag):
        n = cur[0]
        n.close = p.CurrentByteIndex
        cur[0] = n.up

    def data(s):
        cur[0].text += s
    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, data
    p.Parse(raw, True)
    return root


def child(n, tag):
    for k in n.kids:
        if k.tag == tag:
            return k.text.strip()
    return ''


def place(t):
    t = re.sub(re.escape(TAG) + r'(?:<control type="group"><!--z-->(?:(?!<include).)*)?<include content="MyStar_[SML]">.*?</include>(?:<!--/z--></control>)?\n?', '', t, flags=re.S)
    raw = t.encode('utf-8')
    root = tree(raw)
    spots, beside = {}, set()                    # (parent's closing tag, rect) -> [visible, ...]
    grows = {}                                   # the same -> the zoom the poster itself has in focus

    def zoom(k):
        """a poster that grows on its own (Home's strips): the star has to grow with it to stay in the corner"""
        out = []
        for a in k.kids:
            if a.tag == 'animation' and (a.attr.get('effect') == 'zoom' or any(e.attr.get('type') == 'zoom' for e in a.kids)):
                out.append(raw[a.start:a.close + len('</animation>')].decode('utf-8'))
                assert out[-1].endswith('</animation>'), out[-1]
        return ''.join(out)

    def walk(n, inc, lay):
        if n.tag == 'include' and n.attr.get('name'):
            inc = n.attr['name']
        if n.tag in ('itemlayout', 'focusedlayout'):
            lay = True
        if inc in SKIP_INC:
            return
        for k in n.kids:
            if k.tag == 'control' and k.attr.get('type') == 'image' and (lay or 'Tile' in inc) and (
                    POSTER.search(child(k, 'texture')) or SQUARE.search(child(k, 'texture'))):
                rect = tuple(child(k, a) or '0' for a in ('left', 'top', 'width', 'height'))
                w = rect[2]
                if (w.isdigit() and 82 <= int(w)) or w.startswith('$PARAM'):
                    if SQUARE.search(child(k, 'texture')):
                        beside.add((n.close, rect))
                    spots.setdefault((n.close, rect), []).append(child(k, 'visible'))
                    grows[(n.close, rect)] = zoom(k)
            elif (k.tag == 'control' and k.attr.get('type') == 'image' and not lay and BESIDE.match(inc) and BPOSTER.search(child(k, 'texture'))):
                rect = tuple(child(k, a) or '0' for a in ('left', 'top', 'width', 'height'))
                beside.add((n.close, rect))
                spots.setdefault((n.close, rect), []).append(child(k, 'visible'))
            walk(k, inc, lay)
    walk(root, '', False)
    out = raw
    for (at, rect), vis in sorted(spots.items(), key=lambda s: -s[0][0]):
        vis = [re.sub(r'(^|\s*\+\s*)!?\$EXP\[Aeon_FGlass\]', '', v).strip(' +') for v in vis]      # drawn once per theme family
        conds = sorted(set(vis))
        if (at, rect) in beside:
            conds = [' + '.join([TITLE] + (['[%s]' % c] if c else [])) for c in conds]
        w = int(rect[2]) if rect[2].isdigit() else 200
        size = 'S' if w < 135 else 'M' if w <= 300 else 'L'
        x = '<include content="MyStar_%s">%s%s</include>' % (
            size, ''.join('<param name="%s" value="%s"/>' % (a, v) for a, v in zip('xywh', rect)),
            '' if '' in conds else '<param name="visible" value="%s"/>' % ' | '.join('[%s]' % c for c in conds))
        if grows.get((at, rect)):
            x = '<control type="group"><!--z-->%s%s<!--/z--></control>' % (grows[(at, rect)], x)
        out = out[:at] + (TAG + x + '\n').encode('utf-8') + out[at:]
    return out.decode('utf-8'), len(spots)


def posters():
    n = 0
    for p in sorted(glob.glob(os.path.join(D, '*.xml'))):
        t = rd(p)
        if os.path.basename(p) in SKIP or not (POSTER.search(t) or TAG in t):
            continue
        new, k = place(t)
        if k or new != t:
            print('  %-28s %3d posters%s' % (os.path.basename(p), k, '' if wr(p, new) else ' (same)'))
        n += k
    return n


# ------------------------------------------------------------------ settings, lists, music
def settings():
    p = os.path.join(D, 'SkinSettings.xml')
    t = rd(p)
    try:
        s, e = sr.item_span(t, ROW)
        t = t[:s].rstrip(' \t').rstrip('\n') + t[e:]
    except ValueError:
        pass
    item = sr.clone(t, TOGGLE, ROW).replace('<!-- row %d -->' % ROW, '<!-- row %d (myrating_0591) -->' % ROW)
    for old, new in (('$LOCALIZE[31875]', '$ADDON[skin.aeon.fuse %d]' % S_ROW), ('aeon.osd.noflags', OFF), ('aeon/icons/flag.png', STAR)):
        assert old in item, old
        item = item.replace(old, new)
    t = sr.insert_after(t, AFTER, item)
    t = sr.set_item_visible(t, ROW, None)
    t = sr.renav(t, LIST)
    wr(p, t)
    q = os.path.join(D, 'Includes_Settings.xml')
    wr(q, sr.add_help(rd(q), ROW, H_ROW))


LISTS = [('aeon_movies_myrating', 'movies', 'My highest rated movies', 'videos'), ('aeon_tv_myrating', 'tvshows', 'My highest rated TV shows', 'videos'),
         ('aeon_albums_myrating', 'albums', 'My highest rated albums', 'music'), ('aeon_songs_myrating', 'songs', 'My highest rated songs', 'music')]


def lists():
    for name, kind, label, _ in LISTS:
        wr(os.path.join(SKIN, 'playlists', name + '.xsp'), '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<smartplaylist type="%s">
	<name>%s</name>
	<match>all</match>
	<rule field="userrating" operator="greaterthan"><value>0</value></rule>
	<limit>50</limit>
	<order direction="descending">userrating</order>
</smartplaylist>
''' % (kind, label))
    p = os.path.join(SKIN, 'shortcuts', 'skinvariables-shortcut-config.json')
    t = rd(p)
    data = json.loads(t)
    rows = data['grouping://shortcuts/']
    rows[:] = [r for r in rows if '_myrating.xsp' not in r.get('path', '')]
    at = next(i for i, r in enumerate(rows) if r['name'] == 'Recently watched sets') + 1
    rows[at:at] = [{'name': label, 'path': 'special://skin/playlists/%s.xsp' % name, 'icon': 'special://skin/media/common/aeon_mi_star.png',
                    'link': 'false', 'node': node} for name, _, label, node in LISTS]
    indent = len(re.search(r'\n( +)"', t).group(1))
    wr(p, json.dumps(data, indent=indent, ensure_ascii=False) + ('\n' if t.endswith('\n') else ''))


MINE = 'String.IsEqual(Window(Home).Property(aeon.song.mineid),MusicPlayer.DBID)'
DBID = 'Integer.IsGreater(MusicPlayer.DBID,0)'


def music():
    p = os.path.join(D, 'MusicOSD.xml')
    t = rd(p)
    t = re.sub(r'\t*<!-- Rate \(0\.59\.1.*?</include>\n', '', t, flags=re.S)
    a = t.index('RunScript(script.aeon.helper,albumview)')
    e = t.index('</include>\n', a) + len('</include>\n')
    t = t[:e] + '''				<!-- Rate (0.59.1, _src/myrating_0591.py): the rating card for the song playing; library songs only, like Album -->
				<include content="Aeon_OSD_IconBtn">
					<param name="nav" value="AeonM_"/>
					<param name="id" value="70058"/>
					<param name="label" value="$VAR[Aeon_OSD_LblRate]"/>
					<param name="icon" value="aeon/icons/star.png"/>
					<param name="onclick" value="RunScript(script.aeon.helper,rate,song)"/>
					<param name="active" value="$EXP[Aeon_SongRated]"/>
					<param name="visible" value="%s"/>
				</include>
''' % DBID + t[e:]
    t = t.replace('70057 album.', '70057 album, 70058 rate.')
    # the rating card is see-through and stands over the buttons: fade them while it is open, or the button in focus
    # looks like a highlight in the card
    fade = '\t\t\t<animation effect="fade" start="100" end="0" time="150" condition="Window.IsVisible(1181)">Conditional</animation><!-- card -->\n'
    t = t.replace(fade, '')
    g = '\t\t<control type="group" id="200">\n'
    assert t.count(g) == 1
    t = t.replace(g, g + fade)
    wr(p, t)
    p = os.path.join(D, 'Includes_Aeon_OSD.xml')
    t = rd(p)
    t = re.sub(r'\t<!-- rate the song.*?<!-- rate end -->\n', '', t, flags=re.S)
    a = t.index('\t<variable name="Aeon_OSD_LblAlbum">')
    t = t[:a] + '''	<!-- rate the song (0.59.1, _src/myrating_0591.py): the rating given just now, else the one Kodi read when the song began -->
	<expression name="Aeon_SongRated">[%s + !String.IsEmpty(Window(Home).Property(aeon.song.mine))] | [!%s + !String.IsEmpty(MusicPlayer.UserRating)]</expression>
	<variable name="Aeon_OSD_LblRate">
		<value condition="%s + !String.IsEmpty(Window(Home).Property(aeon.song.mine))">[COLOR a6ffffff]$LOCALIZE[38018]:[/COLOR]  [B]$INFO[Window(Home).Property(aeon.song.mine)] / 10[/B]</value>
		<value condition="!String.IsEmpty(MusicPlayer.UserRating)">[COLOR a6ffffff]$LOCALIZE[38018]:[/COLOR]  [B]$INFO[MusicPlayer.UserRating] / 10[/B]</value>
		<value>[B]$ADDON[skin.aeon.fuse %d][/B]</value>
	</variable>
	<!-- rate end -->
''' % (MINE, MINE, MINE, S_SONG) + t[a:]
    wr(p, t)
    # Left / Right: ... Album <> Rate <> Previous; both buttons show for the same songs
    p = os.path.join(D, 'Includes_Aeon_Sub.xml')
    t = rd(p)
    t = re.sub(r'\t<variable name="AeonM_(Left|Right)70058">.*?</variable>\n', '', t, flags=re.S)
    a = t.index('\t<variable name="AeonM_Left600">')
    t = t[:a] + t[a:].replace('<value condition="%s">SetFocus(70057)</value>' % DBID, '<value condition="%s">SetFocus(70058)</value>' % DBID, 1)
    a = t.index('\t<variable name="AeonM_Right70057">')
    e = t.index('\t</variable>\n', a) + len('\t</variable>\n')
    t = t[:a] + '''	<variable name="AeonM_Right70057">
		<value>SetFocus(70058)</value>
	</variable>
	<variable name="AeonM_Left70058">
		<value>SetFocus(70057)</value>
	</variable>
	<variable name="AeonM_Right70058">
		<value>SetFocus(600)</value>
	</variable>
''' + t[e:]
    wr(p, t)


if __name__ == '__main__':
    includes()
    print('posters with a star:', posters())
    settings()
    lists()
    music()
