# -*- coding: utf-8 -*-
"""0.56.56 File manager, Aeon and Aeon Glass (user's canvas notes: Aeon "scrollbar now overlapping arrow", Aeon Glass
"now you have clipped the arrow instead"): fmsb put the left card's scroll bar outside the card, right edge - in the
40 px gap between the cards where the two-way arrow sits. The left card's scroll bar now sits outside its LEFT edge
(x 104, mirroring the right card's, outside its right edge), so the gap is the arrow's alone and the focus bars stay
flush. Left from the left list reaches its scroll bar, Right goes to the other list. Fused Glass keeps its inner
scroll bars. FM_Side gets the params sbx (scroll bar x in the card), sb_onleft. Run after _src/fmsb_05656.py. Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
MARK = '<!-- 0.56.56 fmarrow -->'


def rep(s, old, new, n=1):
    if s.count(old) != n:
        raise SystemExit('fmarrow: %d x %r' % (s.count(old), old[:90]))
    return s.replace(old, new)


def misc(s):
    i = s.index('<include name="FM_Side">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    if MARK in b:
        return s
    for cond in ('!Skin.HasSetting(aeon.vglass)"><!-- 0.56.56 fmsb: scroll bar outside the card -->',
                 'Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">'):
        k = b.index('<include content="AG_Scrollbar" condition="' + cond)
        e = b.index('</include>', k)
        seg = b[k:e]
        seg = rep(seg, '<param name="left" value="824"/>', '<param name="left" value="$PARAM[sbx]"/>')
        seg = rep(seg, '<param name="onleft" value="$PARAM[list]"/>', '<param name="onleft" value="$PARAM[sb_onleft]"/>')
        b = b[:k] + seg + b[e:]
    b = b.replace('<include name="FM_Side">', '<include name="FM_Side">' + MARK, 1)
    return s[:i] + b + s[j:]


LEFT_OLD = ('\t\t<include content="FM_Side">\n\t\t\t<param name="x" value="120"/>\n\t\t\t<param name="list" value="20"/>\n'
            '\t\t\t<param name="path" value="101"/>\n\t\t\t<param name="scroll" value="60"/>\n'
            '\t\t\t<param name="onleft_if" value="true"/>\n\t\t\t<param name="onleft" value="noop"/>\n\t\t\t<param name="onleft_else" value="noop"/>\n'
            '\t\t\t<param name="onright_if" value="[Container(20).HasNext | Container(20).HasPrevious]"/>\n'
            '\t\t\t<param name="onright" value="60"/>\n\t\t\t<param name="onright_else" value="21"/>\n'
            '\t\t\t<param name="sb_onright" value="21"/>\n\t\t</include>\n')
RIGHT_TAIL = '\t\t\t<param name="sb_onright" value="noop"/>\n\t\t</include>'   # (the FM_Classic slice ends here)
RTAIL = '\t\t\t<param name="sb_onright" value="noop"/>\n\t\t\t<param name="sbx" value="824"/>\n\t\t\t<param name="sb_onleft" value="21"/>\n\t\t</include>'


def fused(s):
    i = s.index('<include name="FM_Classic">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    if MARK in b:
        return s
    fg = LEFT_OLD.replace('<include content="FM_Side">', '<include content="FM_Side" condition="Skin.HasSetting(aeon.fglass)">', 1)
    fg = fg.replace('\t\t\t<param name="sb_onright" value="21"/>\n',
                    '\t\t\t<param name="sb_onright" value="21"/>\n\t\t\t<param name="sbx" value="824"/>\n\t\t\t<param name="sb_onleft" value="20"/>\n')
    ag = ('\t\t<include content="FM_Side" condition="!Skin.HasSetting(aeon.fglass)">' + MARK + '<!-- scroll bar outside the left edge -->\n'
          '\t\t\t<param name="x" value="120"/>\n\t\t\t<param name="list" value="20"/>\n\t\t\t<param name="path" value="101"/>\n\t\t\t<param name="scroll" value="60"/>\n'
          '\t\t\t<param name="onleft_if" value="[Container(20).HasNext | Container(20).HasPrevious]"/>\n\t\t\t<param name="onleft" value="60"/>\n\t\t\t<param name="onleft_else" value="noop"/>\n'
          '\t\t\t<param name="onright_if" value="true"/>\n\t\t\t<param name="onright" value="21"/>\n\t\t\t<param name="onright_else" value="21"/>\n'
          '\t\t\t<param name="sb_onright" value="20"/>\n\t\t\t<param name="sbx" value="-16"/>\n\t\t\t<param name="sb_onleft" value="noop"/>\n\t\t</include>\n')
    b = rep(b, LEFT_OLD, fg + ag)
    # the right side, once per look: Fused Glass as it was; Aeon / Aeon Glass, Left goes straight to the left list
    k = b.index('\t\t<include content="FM_Side">\n\t\t\t<param name="x" value="980"/>')
    e = b.index(RIGHT_TAIL, k) + len(RIGHT_TAIL)
    right = b[k:e].replace(RIGHT_TAIL, RTAIL)
    rfg = right.replace('<include content="FM_Side">', '<include content="FM_Side" condition="Skin.HasSetting(aeon.fglass)">', 1)
    rag = right.replace('<include content="FM_Side">', '<include content="FM_Side" condition="!Skin.HasSetting(aeon.fglass)">', 1)
    rag = rep(rag, '<param name="onleft_if" value="[Container(20).HasNext | Container(20).HasPrevious]"/>', '<param name="onleft_if" value="true"/>')
    rag = rep(rag, '<param name="onleft" value="60"/>', '<param name="onleft" value="20"/>')
    b = b[:k] + rfg + '\n' + rag + b[e:]
    return s[:i] + b + s[j:]


def main():
    for fn, f in (('Includes_Misc.xml', misc), ('Includes_Fused.xml', fused)):
        p = os.path.join(D, fn)
        s = io.open(p, encoding='utf-8').read()
        t = f(s)
        if t != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
            print('fmarrow:', fn)


if __name__ == '__main__':
    main()
