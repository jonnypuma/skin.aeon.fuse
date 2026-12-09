# -*- coding: utf-8 -*-
"""0.57.8 Home: lists after play / stop. The user (2026-12-09): "the home menu submenu loading, can't it start by
loading the first category ... then next category, then the next instead of loading all? it's taking too long to load
and show", then "do we have to reload the home item submenus on every play or stop? isn't it better to refresh when
idle for x minutes?"

Measured on the box (Kodi 22, 2026-12-09): back on Home after a video, all 21 Home lists loaded again at once (three
job workers, in XML order: 12 spotlights, then the submenu nodes, then the strips), so the strip under the focused item
(TV shows: Recently added episodes) was back after 15 s, hidden behind "Loading..." the whole time.
Kodi's rule (guilib/listproviders/DirectoryProvider.cpp): on every play / resume / stop it marks stale each list with
no sort or sorted by last played, date added, play count or last used; on a library change (watched mark, resume
point) each list that holds videos / songs. A list that is hidden (and cannot take focus) is not updated: its reload
waits until it is shown.
Now:
  1. the submenu node lists of Home (script.skinvariables: 9391, 9392, 93911-93913, the Power lists) sort by
     "playlist" (stable, keeps the menu's order) so play / stop no longer reloads them (7 Python plugin runs each time);
     they still reload when the menu is edited (SkinVariables.ShortcutsNode.Reload).
  2. aeon.hq.hold (Window Home) is set when playback starts (timer aeonhqplay); while it is set the strips and
     spotlights of the other Home items are hidden, so they keep their rows and do not reload. Home idle for two
     minutes (no video playing) clears it (aeonhqfree) and they refresh then; an item that gets the focus shows its
     own lists at once (and refreshes them if they are stale).
  3. a strip that refreshes keeps its row on screen and Down goes straight in; "Loading..." and the wait only when it
     has no titles yet or its category just changed. aeon.hq.sl.<sec> = the category (aeon.subsel.<sec>) whose
     titles the strip holds: timers aeonhqsw_<sec>_a (the strip loads another category -> aeon.hq.sw.<sec>) and
     _b (that load ended -> aeon.hq.sl.<sec>). Home's onload sets an empty aeon.subsel.<sec> to 1.
Run from the skin folder; safe to run again."""
import io
import re
import sys

HOME = '1080i/Includes_Aeon_Home.xml'
TIMERS = '1080i/Timers.xml'
HOMEWIN = '1080i/Home.xml'
MARK = '0.57.8 homeq'
SECS = (('movies', 9301, 'Aeon_H_Movies'), ('tv', 9302, 'Aeon_H_TV'), ('music', 9303, 'Aeon_H_Music'))
HOLD = 'String.IsEmpty(Window(Home).Property(aeon.hq.hold))'
# spotlight list -> the Home item it belongs to
SPOTS = {9421: '$EXP[Aeon_H_Movies]', 9422: '$EXP[Aeon_H_TV]', 9423: '$EXP[Aeon_H_Music]'}
for n, cid in enumerate((9411, 9412, 9413, 9415, 9416, 9417, 9418, 9419, 9420, 9424), 1):
    SPOTS[cid] = 'String.IsEqual(Container(9000).ListItem.Label2,custom%d)' % n


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wr(p, t):
    io.open(p, 'w', encoding='utf-8', newline='').write(t)


def nl(t):
    return '\r\n' if '\r\n' in t else '\n'


def switching(sec):
    return ('!String.IsEqual(Window(Home).Property(aeon.subsel.%s),Window(Home).Property(aeon.hq.sl.%s))'
            % (sec, sec))


def refreshing(sec, cid):
    """the strip loads and has no titles yet or holds another category's titles (not a plain refresh)"""
    return ('[Container(%d).IsUpdating + [!Integer.IsGreater(Container(%d).NumItems,0) | %s]]'
            % (cid, cid, switching(sec)))


def home(t):
    n = nl(t)
    # 1. submenu node lists: a sort Kodi's play / stop rule leaves alone
    t, c1 = re.subn(r'<content>(plugin://script\.skinvariables/\?info=get_shortcuts_node)', r'<content sortby="playlist">\1', t)
    t, c2 = re.subn(r'<content>(\$VAR\[Aeon_H_NodeFix_(?:movies|tv|music)\]</content>)', r'<content sortby="playlist">\1', t)
    # 2. hold: expressions + the strips' visible param + the spotlights
    if 'name="Aeon_HQ_movies"' not in t:
        exps = ''.join('\t<expression name="Aeon_HQ_%s">[%s | $EXP[%s]]</expression>%s' % (sec, HOLD, exp, n)
                       for sec, _, exp in SECS)
        anchor = '\t<expression name="Aeon_H_StripLoad">'
        assert anchor in t
        t = t.replace(anchor, '\t<!-- ' + MARK + ': lists of other Home items wait after play / stop (_src/homeq_0578.py) -->' + n
                      + exps + anchor, 1)
    c3 = 0
    for sec, cid, _ in SECS:
        pat = re.compile(r'(<param name="id" value="%d"/>\s*<param name="sec" value="%s"/>\s*<param name="visible" value=")true("/>)'
                         % (cid, sec))
        t, k = pat.subn(r'\g<1>$EXP[Aeon_HQ_%s]\2' % sec, t)
        c3 += k
    c4 = 0
    for cid, cond in sorted(SPOTS.items()):
        m = re.search(r'<control type="wraplist" id="%d">' % cid, t)
        assert m, cid
        end = t.index('</control>', m.end())
        block = t[m.start():end]
        if 'aeon.hq.hold' in block:
            continue
        fade = re.search(r'\n([ \t]*)<animation effect="fade"[^\n]*Conditional</animation>\r?\n', block)
        assert fade, cid
        ins = '%s<visible>[%s | %s]</visible>%s' % (fade.group(1), HOLD, cond, n)
        block = block[:fade.end()] + ins + block[fade.end():]
        t = t[:m.start()] + block + t[end:]
        c4 += 1
    # 3. a refreshing strip stays on screen; Loading... / the wait only for a first load or a new category
    old = 'condition="[!Control.HasFocus($PARAM[id]) | Container($PARAM[id]).IsUpdating | ![$PARAM[visible]]]"'
    new = ('condition="[!Control.HasFocus($PARAM[id]) | [Container($PARAM[id]).IsUpdating + [!Integer.IsGreater('
           'Container($PARAM[id]).NumItems,0) | !String.IsEqual(Window(Home).Property(aeon.subsel.$PARAM[sec]),'
           'Window(Home).Property(aeon.hq.sl.$PARAM[sec]))]] | ![$PARAM[visible]]]"')
    c5 = t.count(old)
    t = t.replace(old, new)
    c6 = 0
    for sec, cid, _ in SECS:
        old = '| Container(%d).IsUpdating]]' % cid               # Aeon_H_StripLoad
        if old in t:
            t = t.replace(old, '| %s]]' % refreshing(sec, cid), 1)
            c6 += 1
        old = '[!Integer.IsGreater(Container(%d).NumItems,0) | Container(%d).IsUpdating]' % (cid, cid)   # Down: wait
        if old in t:
            t = t.replace(old, '[!Integer.IsGreater(Container(%d).NumItems,0) | %s]' % (cid, refreshing(sec, cid)))
            c6 += 1
        old = 'Integer.IsGreater(Container(%d).NumItems,0) + !Container(%d).IsUpdating">SetFocus(%d)' % (cid, cid, cid)
        if old in t:
            t = t.replace(old, 'Integer.IsGreater(Container(%d).NumItems,0) + !%s">SetFocus(%d)'
                          % (cid, refreshing(sec, cid), cid))
            c6 += 1
    print('home: nodes %d+%d, strips %d, spotlights %d, slide %d, load/down %d' % (c1, c2, c3, c4, c5, c6))
    return t


def timers(t):
    if 'aeonhqplay' in t:
        return t
    n = nl(t)
    guard = 'Window.IsActive(home) + Integer.IsGreater(Container(9000).NumItems,0)'
    parts = [
        '\t<!-- ' + MARK + ' (generated by _src/homeq_0578.py) -->',
        '\t<timer>',
        '\t\t<name>aeonhqplay</name>',
        '\t\t<description>0.57.8 playback starts: the strips and spotlights of the Home items without the focus wait '
        '(aeon.hq.hold); Kodi marks most Home lists stale on every play / stop</description>',
        '\t\t<start>Player.HasMedia + String.IsEmpty(Window(Home).Property(aeon.hq.playing))</start>',
        '\t\t<stop>true</stop>',
        '\t\t<onstart>SetProperty(aeon.hq.playing,1,home)</onstart>',
        '\t\t<onstart>SetProperty(aeon.hq.hold,1,home)</onstart>',
        '\t</timer>',
        '\t<timer>',
        '\t\t<name>aeonhqstop</name>',
        '\t\t<description>0.57.8 playback ended (the next start holds again)</description>',
        '\t\t<start>!Player.HasMedia + !String.IsEmpty(Window(Home).Property(aeon.hq.playing))</start>',
        '\t\t<stop>true</stop>',
        '\t\t<onstart>ClearProperty(aeon.hq.playing,home)</onstart>',
        '\t</timer>',
        '\t<timer>',
        '\t\t<name>aeonhqfree</name>',
        '\t\t<description>0.57.8 Home idle for two minutes, no video: the waiting lists refresh</description>',
        '\t\t<start>!String.IsEmpty(Window(Home).Property(aeon.hq.hold)) + Window.IsActive(home) + System.IdleTime(120)'
        ' + !Player.HasVideo</start>',
        '\t\t<stop>true</stop>',
        '\t\t<onstart>ClearProperty(aeon.hq.hold,home)</onstart>',
        '\t</timer>',
    ]
    for sec, cid, _ in SECS:
        parts += [
            '\t<timer>',
            '\t\t<name>aeonhqsw_%s_a</name>' % sec,
            '\t\t<description>0.57.8 the %s strip loads another category</description>' % sec,
            '\t\t<start>%s + Container(%d).IsUpdating + %s + !String.IsEqual(Window(Home).Property(aeon.subsel.%s),'
            'Window(Home).Property(aeon.hq.sw.%s))</start>' % (guard, cid, switching(sec), sec, sec),
            '\t\t<stop>true</stop>',
            '\t\t<onstart>SetProperty(aeon.hq.sw.%s,$INFO[Window(Home).Property(aeon.subsel.%s)],home)</onstart>'
            % (sec, sec),
            '\t</timer>',
            '\t<timer>',
            '\t\t<name>aeonhqsw_%s_b</name>' % sec,
            '\t\t<description>0.57.8 that load ended: the strip holds that category</description>',
            '\t\t<start>%s + !String.IsEmpty(Window(Home).Property(aeon.hq.sw.%s)) + !Container(%d).IsUpdating</start>'
            % (guard, sec, cid),
            '\t\t<stop>true</stop>',
            '\t\t<onstart>SetProperty(aeon.hq.sl.%s,$INFO[Window(Home).Property(aeon.hq.sw.%s)],home)</onstart>'
            % (sec, sec),
            '\t\t<onstart>ClearProperty(aeon.hq.sw.%s,home)</onstart>' % sec,
            '\t</timer>',
        ]
    parts.append('\t<!-- 0.57.8 homeq end -->')
    block = n.join(parts) + n
    assert t.rstrip().endswith('</timers>')
    i = t.rindex('</timers>')
    return t[:i] + block + t[i:]


def homewin(t):
    if 'homeq' in t:
        return t
    n = nl(t)
    lines = ''.join('\t<onload condition="String.IsEmpty(Window(Home).Property(aeon.subsel.%s))">'
                    'SetProperty(aeon.subsel.%s,1,home)</onload>%s' % (sec, sec, n) for sec, _, _ in SECS)
    m = re.search(r'\n(\t<onload)', t)
    assert m
    return t[:m.start() + 1] + '\t<!-- ' + MARK + ': the strips start on their first category -->' + n + lines + t[m.start() + 1:]


def main():
    for path, fn in ((HOME, home), (TIMERS, timers), (HOMEWIN, homewin)):
        t = rd(path)
        u = fn(t)
        if u != t:
            wr(path, u)
            print('written', path)
        else:
            print('unchanged', path)


if __name__ == '__main__':
    sys.exit(main())
