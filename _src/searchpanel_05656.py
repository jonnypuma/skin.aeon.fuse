# -*- coding: utf-8 -*-
"""0.56.56 Fused Glass Live TV Search (user: "There is two New search... buttons, why is there one on the side"): the
PVR side panel (Misc_PVRInfoPanel) repeated the focused row's name for Kodi's "New search..." / "Saved searches" rows,
which are no programmes. In the Search windows the panel shows only for a result (one with a channel). Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Misc.xml')
COND = ('<visible>![[Window.IsActive(TVSearch) | Window.IsActive(RadioSearch)] + String.IsEmpty(ListItem.ChannelName)]</visible>'
        '<!-- 0.56.56 searchpanel -->')


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'searchpanel' in s:
        return
    i = s.index('\t<include name="Misc_PVRInfoPanel">')
    old = '<visible>Integer.IsGreater(Container.NumItems,0)</visible>'
    j = s.index(old, i)
    s = s[:j + len(old)] + COND + s[j + len(old):]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('searchpanel: Includes_Misc.xml')


if __name__ == '__main__':
    main()
