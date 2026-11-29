# -*- coding: utf-8 -*-
"""0.56.59 ratingprev: the preview card of Skin settings > Widget screens: ratings (row 9751) showed the sample ratings
in one line ("IMDb 7.8   TMDb 7.4   RT 91   Trakt ...") that the 248 px card cut off. The user, 2026-11-28: "they
need to be shown vertically on the mock preview panel, not horizontally". Now one rating a line, each only while
that rating is switched on (Details > Ratings), the "7.8 / 10" sample when none is. Repeatable."""
import io
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'SkinSettings.xml')
MARK = '<!-- 0.56.59 ratingprev -->'
LINES = [('aeon.rating.imdb', 'IMDb 7.8'), ('aeon.rating.tmdb', 'TMDb 7.4'), ('aeon.rating.rt', 'RT 91'), ('aeon.rating.trakt', '$LOCALIZE[31194]')]
ANY = ' | '.join('Skin.HasSetting(%s)' % k for k, _ in LINES)

s = io.open(F, encoding='utf-8').read()
if MARK not in s:
    a = s.index('<control type="group"><visible>Control.HasFocus(9751)</visible>')
    b = s.index('<label>$VAR[Aeon_PrevRating]</label>', a)
    m = list(re.finditer(r'<control type="label">', s[a:b]))[-1]
    c = a + m.start()
    d = s.index('</control>', b) + len('</control>')
    old = s[c:d]
    font = re.search(r'<font>(.*?)</font>', old).group(1)
    left = re.search(r'<left>(\d+)</left>', old).group(1)
    top = re.search(r'<top>(\d+)</top>', old).group(1)
    width = re.search(r'<width>(\d+)</width>', old).group(1)
    rows = ''.join('<control type="label"><width>%s</width><height>40</height><aligny>center</aligny><font>%s</font>'
                   '<textcolor>$VAR[Aeon_PrevRatingColor]</textcolor><label>%s</label><visible>Skin.HasSetting(%s)</visible></control>'
                   % (width, font, text, key) for key, text in LINES)
    rows += ('<control type="label"><width>%s</width><height>40</height><aligny>center</aligny><font>%s</font>'
             '<textcolor>$VAR[Aeon_PrevRatingColor]</textcolor><label>7.8  /  10</label><visible>![%s]</visible></control>'
             % (width, font, ANY))
    new = ('%s<control type="grouplist"><left>%s</left><top>%s</top><width>%s</width><height>%d</height><itemgap>0</itemgap>'
           '<orientation>vertical</orientation>%s</control>' % (MARK, left, top, width, 40 * len(LINES), rows))
    s = s[:c] + new + s[d:]
    io.open(F, 'w', encoding='utf-8', newline='').write(s)
print('ok')
