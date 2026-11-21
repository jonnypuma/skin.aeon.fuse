# -*- coding: utf-8 -*-
"""0.56.56 (user: "Mood setting: remove it"). The Mood row (9510, aeon.mood: auto / morning / afternoon / evening /
night) was the base skin's time-of-day switch. AG_IsNight has been pinned true for a long time, so it changed nothing,
and its page ("time") is no longer in the settings categories. The row goes; Bedtime (9511) and the Weather row (9512)
on that page stay, wired to each other. The aeon.mood expressions in Includes_Aeon.xml stay inert (night pinned).
Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'SkinSettings.xml')


def main():
    s = io.open(P, encoding='utf-8').read()
    if 'id="9510"' not in s:
        return
    k = s.index('<param name="id" value="9510"/>')
    a = s.rfind('\t\t\t<control type="group">\n\t\t\t\t<top>191</top>', 0, k)
    e = s.index('\n\t\t\t<control type="group">\n\t\t\t\t<top>261</top>', k)
    if a < 0 or k - a > 400:
        raise SystemExit('nomood: row start')
    s = s[:a] + s[e + 1:]
    # 9511 <-> 9512 only
    i = s.index('<control type="button" id="9511">')
    s = s[:i] + s[i:].replace('<onup>9510</onup>', '<onup>9512</onup>', 1)
    i = s.index('<control type="button" id="9512">')
    s = s[:i] + s[i:].replace('<ondown>9510</ondown>', '<ondown>9511</ondown>', 1)
    if '9510</on' in s:
        raise SystemExit('nomood: a link to 9510 is left')
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('nomood: SkinSettings.xml')


if __name__ == '__main__':
    main()
