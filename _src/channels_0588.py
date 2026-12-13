# -*- coding: utf-8 -*-
"""0.58.8 sound with more than 8 channels gets its layout (user: Psycho in Movie sets, "an empty chip after PCM"):
the channel texts ran from 1.0 to 7.1, so a 12 channel track (three films in the library) gave a chip without text.
10 = 5.1.4, 12 = 7.1.4, 14 = 9.1.4, 16 = 9.1.6, in every channel text of the skin, plus the width of the audio chip in
the Fused Glass rows (audfit_0577's FG_AuB_<w>; the widest bucket is the limit). Not read ahead by the helper for a
list's last rows (endchips): such a row shows the codec alone until Kodi has reached it.
Run LAST (after audfit / chipfit and endchips). Repeatable."""
import glob
import io
import os
import re

import audfit_0577 as a

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
NEW = (('16', '9.1.6'), ('14', '9.1.4'), ('12', '7.1.4'), ('10', '5.1.4'))
MARK = '<!--ch+-->'
RAW = 'Integer.IsEqual(ListItem.AudioChannels,%s)'
MORE = ' | '.join(RAW % n for n, _ in NEW) + ' | '


def texts(t):
    t = re.sub(r'\n[^\n]*' + re.escape(MARK), '', t)

    def add(m):
        out = m.group(0)
        for n, text in NEW:
            out += '\n%s<value condition="%s.IsEqual(%s,%s)">%s%s</value>%s' % (m.group(1), m.group(2), m.group(3), n, m.group(4), text, MARK)
        return out
    return re.subn(r'(?m)^([ \t]*)<value condition="\[?(Integer|String)\.IsEqual\(((?:Container\([^()]*\)\.ListItem|ListItem|VideoPlayer)\.AudioChannels),8\)[^"\n]*">( ?)7\.1</value>', add, t)


def buckets(t):
    tail = re.compile(r' \| \[\$EXP\[FG_AuX_\d+\] \+ \[%s(?: \| %s)*\]\]<!--' .replace('<!--', '') % ((r'Integer\.IsEqual\(ListItem\.AudioChannels,1[0246]\)',) * 2))
    t = tail.sub('', t).replace('![' + MORE, '![')
    have = sorted(int(x) for x in re.findall(r'<expression name="FG_AuB_(\d+)">', t))
    if not have:
        raise SystemExit('channels: no FG_AuB')
    t = t.replace('![[Integer.IsEqual(ListItem.AudioChannels,8)', '![' + MORE + '[Integer.IsEqual(ListItem.AudioChannels,8)')
    per = {}
    for k, (name, _, withch) in enumerate(a.CODECS):
        for n, text in NEW if withch else ():
            w = a.chip_width(name + ' ' + text)
            w = min([x for x in have if x >= w] or [have[-1]])
            per.setdefault(w, {}).setdefault(k, []).append(RAW % n)
    for w, ks in per.items():
        more = ''.join(' | [$EXP[FG_AuX_%d] + [%s]]' % (k, ' | '.join(c)) for k, c in sorted(ks.items()))
        t, n = re.subn(r'(<expression name="FG_AuB_%d">[^<]*)(</expression>)' % w, lambda m: m.group(1) + more + m.group(2), t)
        assert n == 1, w
    return t


def main():
    for p in sorted(glob.glob(os.path.join(D, '*.xml'))):
        s = io.open(p, encoding='utf-8', newline='').read()
        if 'AudioChannels' not in s:
            continue
        crlf = '\r\n' in s
        t, n = texts(s.replace('\r\n', '\n'))
        if 'name="FG_AuB_' in t:
            t = buckets(t)
        t = t.replace('\n', '\r\n') if crlf else t
        print(os.path.basename(p), n, 'texts')
        if t != s:
            io.open(p, 'w', encoding='utf-8', newline='').write(t)


if __name__ == '__main__':
    main()
