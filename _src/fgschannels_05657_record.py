# -*- coding: utf-8 -*-
"""0.56.57 Live TV Channels, Fused Glass and Fusion: the Record button records the FOCUSED channel. It sent
Action(Record), which Kodi's Channels window does not handle (only the Guide and Search do), so Kodi fell through to
"record the playing channel". The button now asks the helper (0.3.129, RunScript(script.aeon.helper,record,number,name)),
which toggles recording on that channel through PVR.Record like the context menu's Record. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
OLD = '<onclick>SetFocus(50)</onclick><onclick>Action(Record)</onclick>'
NEW = ('<onclick>RunScript(script.aeon.helper,record,$ESCINFO[Container(50).ListItem.ChannelNumberLabel],'
       '$ESCINFO[Container(50).ListItem.ChannelName])</onclick>')


def main():
    s = io.open(P, encoding='utf-8').read()
    if OLD in s:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s.replace(OLD, NEW))
        print('record: Includes_Fused.xml')


if __name__ == '__main__':
    main()
