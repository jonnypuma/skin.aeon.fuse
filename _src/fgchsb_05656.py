# -*- coding: utf-8 -*-
"""0.56.56 Fused Glass / Fusion Live TV channels (FG_PVRChannels; user's canvas note: "clipping scrollbar"): the scroll
bar sat inside the list card 6 px from its edge, running into the card's rounded corner. It moves out of the card into
the 28 px gap beside it (x 1106; card 96-1096, the side panel from 1124), as the Fused Glass library lists. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')


def main():
    s = io.open(P, encoding='utf-8').read()
    i = s.index('<include name="FG_PVRChannels">')
    j = s.index('\n\t</include>', i)
    b = s[i:j]
    old = '<include content="AG_Scrollbar"><param name="id" value="60"/><param name="left" value="1082"/>'
    new = '<include content="AG_Scrollbar"><param name="id" value="60"/><param name="left" value="1106"/>'
    if new in b:
        return
    if old not in b:
        raise SystemExit('fgchsb: anchor')
    s = s[:i] + b.replace(old, new, 1) + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgchsb: Includes_Fused.xml')


if __name__ == '__main__':
    main()
