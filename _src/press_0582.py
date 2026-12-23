# -*- coding: utf-8 -*-
"""0.58.2 press feedback on OK (user 2026-12-09: "Press feedback on OK. <-- ok add").

Kodi has no press animation, so every skin button with an id and an <onclick> first sets Window(Home) aeon.press to
its own id; the button carries a one-shot Conditional animation (shrink to 94 %, spring back, 200 ms) that plays when
aeon.press becomes its id. The aeonpress timer in Timers.xml clears the property a second later. Buttons only: lists
whose OK Kodi itself runs (library views, Home rows) are left alone. Reduce motion: no animation.
Idempotent (markers <!--press-->); --undo removes everything it added. Run it again after any generator that writes
buttons (0.59.0: the rating card and Fusion's Search window and channel list had been missed)."""
import io
import os
import re
import sys
import glob

X = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '1080i')
BUTTON = re.compile(r'<control type="button" id="(\d+)">(?:(?!<control\b)(?!</control>).)*?</control>', re.S)
SET = '<!--press--><onclick>SetProperty(aeon.press,%s,home)</onclick>'
ANIM = ('<!--press--><animation type="Conditional" condition="String.IsEqual(Window(Home).Property(aeon.press),%s) + '
        '!Skin.HasSetting(aeon.reducemotion)" reversible="false"><effect type="zoom" start="100" end="94" center="auto" '
        'time="70" tween="sine" easing="out"/><effect type="zoom" start="100" end="106.4" center="auto" time="130" '
        'delay="70" tween="cubic" easing="out"/></animation>')
STRIP = re.compile(r'<!--press--><onclick>SetProperty\(aeon\.press,\d+,home\)</onclick>|<!--press--><animation\b.*?</animation>', re.S)
LOOSE = re.compile(r'<onclick>SetProperty\(aeon\.press,\d+,home\)</onclick>')
TIMER = ('\t<timer><!--press-->\n\t\t<name>aeonpress</name>\n\t\t<description>Clears the OK press feedback property'
         '</description>\n\t\t<start reset="true">!String.IsEmpty(Window(Home).Property(aeon.press))</start>\n'
         '\t\t<stop>Integer.IsGreaterOrEqual(Skin.TimerElapsedSecs(aeonpress),1)</stop>\n'
         '\t\t<onstop>ClearProperty(aeon.press,home)</onstop>\n\t</timer>\n')


def run(undo):
    total = 0
    for p in sorted(glob.glob(os.path.join(X, '*.xml'))):
        if p.endswith('Timers.xml'):
            continue
        t = io.open(p, encoding='utf-8', newline='').read()
        t2 = STRIP.sub('', t)
        n = 0
        if not undo:
            def one(m):
                nonlocal n
                b = m.group(0)
                if '<onclick' not in b:
                    return b
                b = LOOSE.sub('', b)                    # a copy of a button made without the markers has half the effect
                i = b.index('<onclick')
                b = b[:i] + SET % m.group(1) + b[i:]
                end = b.rindex('</control>')
                n += 1
                return b[:end] + ANIM % m.group(1) + b[end:]
            t2 = BUTTON.sub(one, t2)
        if t2 != t:
            io.open(p, 'w', encoding='utf-8', newline='').write(t2)
        total += n
    tp = os.path.join(X, 'Timers.xml')
    t = io.open(tp, encoding='utf-8', newline='').read()
    t2 = re.sub(r'\t<timer><!--press-->.*?</timer>\n', '', t, flags=re.S)
    if not undo:
        t2 = t2.replace('</timers>', TIMER + '</timers>')
    if t2 != t:
        io.open(tp, 'w', encoding='utf-8', newline='').write(t2)
    print('buttons with press feedback:', total)


if __name__ == '__main__':
    run('--undo' in sys.argv)
