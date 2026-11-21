# -*- coding: utf-8 -*-
"""0.56.56 Fusion's Live TV Timers (the week in lanes), Timer rules and Search pages in Aeon and Aeon Glass too, drawn
hard-edged (user, 2026-11-20: Aeon Glass Timers / Search "needs an overhaul"; asked "Port Fusion's designs" - "yes use
fusion's"). Fusion keeps its rounded shapes; Aeon / Aeon Glass get square ones:
  - PVRP_On (Fusion, or not Fused Glass) replaces $EXP[FGS] where the windows switch to these pages (MyPVRTimers.xml,
    MyPVRSearch.xml, the classic list's slide-away and navigation in Includes_Misc.xml)
  - the three pages' rounded textures become variables: fg/rN.png -> a square fill, fg/eN.png -> a square outline,
    fg/sh16.png (the rounded soft shadow) -> nothing, all outside Fused Glass (images only: Kodi does not draw a $VAR
    in a button's focus texture, and these pages have none there)
  - the Aeon tab buttons' Down goes to the page on Timers / Timer rules (their sort row slides away there)
In Aeon / Aeon Glass the pages move down under the header and tab row (Timers / Timer rules 66 px, Search
60 px, below the sort row). Run after _src/fgstimers_05653.py and _src/fgslivetv_05653.py (they write the pages). Repeatable."""
import io
import os
import re

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
ON = '$EXP[PVRP_On]'
PAGES = ('FGS_TimersWeek', 'FGS_TimerRules', 'FGS_Search')
VARS = {}


def var_for(tex):
    m = re.match(r'fg/(r|e)(\d+)\.png$', tex)
    if tex == 'fg/sh16.png':
        name, square = 'PVRP_sh16', ''
    elif m and m.group(1) == 'r':
        name, square = 'PVRP_r%s' % m.group(2), 'common/aeon_row_flat64.png'
    elif m:
        name, square = 'PVRP_e%s' % m.group(2), 'common/aeon_outline_sq.png'
    else:
        return None
    VARS[name] = (tex, square)
    return name


def rw(name, fn):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('pvrport:', name)


def pages(s):
    for name in PAGES:
        i = s.index('<include name="%s">' % name)
        j = s.index('\n', i)
        body = s[i:j]

        def sub(m):
            v = var_for(m.group(1))
            return '>$VAR[%s]<' % v if v else m.group(0)
        body = re.sub(r'>(fg/(?:r\d+|e\d+|sh16)\.png)<', sub, body)
        s = s[:i] + body + s[j:]
    return s


def misc(s):
    s = s.replace('condition="[$EXP[FGS] + [Window.IsActive(TVTimers) | Window.IsActive(TVTimerRules)]]"',
                  'condition="[%s + [Window.IsActive(TVTimers) | Window.IsActive(TVTimerRules)]]"' % ON)
    s = s.replace('$EXP[FGS] + Window.IsActive(TVTimers)', '%s + Window.IsActive(TVTimers)' % ON)
    s = s.replace('$EXP[FGS] + Window.IsActive(TVTimerRules)', '%s + Window.IsActive(TVTimerRules)' % ON)
    # the Aeon tab buttons (Misc_PVRTab): Down to the page on Timers / Timer rules
    old = '<onup>noop</onup>\n\t\t\t\t<ondown>9001</ondown>\n\t\t\t\t<onback>$PARAM[back]</onback>'
    cond = '[Window.IsActive(TVTimers) | Window.IsActive(TVTimerRules)] + !Skin.HasSetting(aeon.fglass)'
    new = ('<onup>noop</onup>\n\t\t\t\t<ondown condition="%s">9100</ondown><ondown condition="![%s]">9001</ondown>\n'
           '\t\t\t\t<onback>$PARAM[back]</onback>' % (cond, cond))
    s = s.replace(old, new, 1)
    if '<expression name="PVRP_On">' not in s:
        block = ('\t<!-- 0.56.56 pvrport: Fusion\'s Timers / Timer rules / Search pages, also in Aeon and Aeon Glass (square there) -->\n'
                 '\t<expression name="PVRP_On">[$EXP[FGS] | !Skin.HasSetting(aeon.fglass)]</expression>\n')
        for name in sorted(VARS):
            rounded, square = VARS[name]
            block += ('\t<variable name="%s">\n\t\t<value condition="Skin.HasSetting(aeon.fglass)">%s</value>\n'
                      '\t\t<value>%s</value>\n\t</variable>\n' % (name, rounded, square))
        k = s.index('\t<include name="Misc_PVRList">')
        s = s[:k] + block + s[k:]
    return s


SHIFT = ('<control type="group"><!-- 0.56.56 pvrport: under the Aeon header and tab row (Fusion has none there) -->'
         '<animation effect="slide" end="0,66" time="0" condition="!Skin.HasSetting(aeon.fglass)">Conditional</animation>')


def timers(s):
    s = s.replace('$EXP[FGS]', ON)
    for page in ('FGS_TimersWeek', 'FGS_TimerRules'):
        line = '<include condition="%s">%s</include>' % (ON, page)
        if line in s and SHIFT + line not in s:
            s = s.replace(line, SHIFT + line + '</control>', 1)
    return s


def search(s):
    s = s.replace('<include content="FGS_Search" condition="$EXP[FGS]"/>', '<include content="FGS_Search" condition="%s"/>' % ON)
    line = '<include content="FGS_Search" condition="%s"/>' % ON
    if SHIFT.replace('0,66', '0,60') + line not in s:
        s = s.replace(line, SHIFT.replace('0,66', '0,60') + line + '</control>', 1)
    return s.replace('<include content="Misc_PVRList" condition="!$EXP[FGS]">', '<include content="Misc_PVRList" condition="!%s">' % ON)


def main():
    rw('Includes_FGSWin.xml', pages)
    if not VARS:                                   # second run: the pages already use the variables
        s = io.open(os.path.join(D, 'Includes_FGSWin.xml'), encoding='utf-8').read()
        for v in set(re.findall(r'\$VAR\[(PVRP_(?:r\d+|e\d+|sh16))\]', s)):
            n = v.split('_')[1]
            VARS[v] = ('fg/%s.png' % n, '' if n == 'sh16' else ('common/aeon_row_flat64.png' if n[0] == 'r' else 'common/aeon_outline_sq.png'))
    rw('Includes_Misc.xml', misc)
    rw('MyPVRTimers.xml', timers)
    rw('MyPVRSearch.xml', search)


if __name__ == '__main__':
    main()
