# -*- coding: utf-8 -*-
"""0.56.56 File manager, Aeon / Aeon Glass (user's canvas notes 2026-11-21: "focus bar overlapping scrollbar", "do not
clip scrollbars with highlight bars"): since fmflush the rows run the card's full width (820), so the focus bar covered
the scroll bar at 802. Outside Fused Glass the scroll bar moves just outside the card (x 824: into the dark divider on
the left card, into the margin on the right one). Fused Glass keeps 802 (its card is 776 wide). Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'fmsb: scroll bar' in s:
        return
    i = s.index('\t<include name="FM_Side">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    old_a = '<include content="AG_Scrollbar" condition="!Skin.HasSetting(aeon.vglass)">\n\t\t\t\t\t<param name="id" value="$PARAM[scroll]"/>\n\t\t\t\t\t<param name="left" value="802"/>'
    new_a = ('<include content="AG_Scrollbar" condition="!Skin.HasSetting(aeon.vglass)"><!-- 0.56.56 fmsb: scroll bar outside the card -->\n'
             '\t\t\t\t\t<param name="id" value="$PARAM[scroll]"/>\n\t\t\t\t\t<param name="left" value="824"/>')
    old_g = '<include content="AG_Scrollbar" condition="Skin.HasSetting(aeon.vglass)">\n\t\t\t\t\t<param name="id" value="$PARAM[scroll]"/>\n\t\t\t\t\t<param name="left" value="802"/>'
    new_g = ('<include content="AG_Scrollbar" condition="Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)">\n'
             '\t\t\t\t\t<param name="id" value="$PARAM[scroll]"/>\n\t\t\t\t\t<param name="left" value="824"/>')
    assert old_a in b and old_g in b
    k = b.index(old_g)
    e = b.index('</include>', k) + len('</include>')
    g_block = b[k:e]
    fg_block = g_block.replace('condition="Skin.HasSetting(aeon.vglass)"', 'condition="Skin.HasSetting(aeon.fglass)"')
    b = b[:k] + g_block.replace(old_g, new_g) + '\n\t\t\t\t' + fg_block + b[e:]
    b = b.replace(old_a, new_a)
    s = s[:i] + b + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fmsb: Includes_Misc.xml')


if __name__ == '__main__':
    main()
