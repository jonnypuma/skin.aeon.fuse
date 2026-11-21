# -*- coding: utf-8 -*-
"""0.56.56 Fused Glass Live TV Timers / Timer rules (user's canvas note on Fused Glass Timers: "needs an overhaul"): the
classic list with a side panel that repeated "Add timer..." gives way to Fusion's pages (the week in lanes, the rule
list), which Aeon / Aeon Glass got square in pvrport; Fused Glass keeps their rounded shapes (the PVRP_* texture
variables are rounded in Fused Glass). PVRP_TOn (every look) replaces PVRP_On wherever Timers / Timer rules switch;
Search keeps PVRP_On (Fused Glass Search stays the classic list). Run after _src/pvrport_05656.py. Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')


def rw(name, fn):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('fgtimers:', name)


def timers(s):
    return s.replace('$EXP[PVRP_On]', '$EXP[PVRP_TOn]')


def misc(s):
    s = s.replace('$EXP[PVRP_On] + [Window.IsActive(TVTimers) | Window.IsActive(TVTimerRules)]',
                  '$EXP[PVRP_TOn] + [Window.IsActive(TVTimers) | Window.IsActive(TVTimerRules)]')
    s = s.replace('$EXP[PVRP_On] + Window.IsActive(TVTimers)', '$EXP[PVRP_TOn] + Window.IsActive(TVTimers)')
    s = s.replace('$EXP[PVRP_On] + Window.IsActive(TVTimerRules)', '$EXP[PVRP_TOn] + Window.IsActive(TVTimerRules)')
    if '<expression name="PVRP_TOn">' not in s:
        a = '\t<expression name="PVRP_On">'
        s = s.replace(a, '\t<expression name="PVRP_TOn">[$EXP[PVRP_On] | Skin.HasSetting(aeon.fglass)]</expression>'
                         '<!-- 0.56.56 fgtimers: Timers / Timer rules pages in every look -->\n' + a, 1)
    return s


def main():
    rw('Includes_Misc.xml', misc)
    rw('MyPVRTimers.xml', timers)


if __name__ == '__main__':
    main()
