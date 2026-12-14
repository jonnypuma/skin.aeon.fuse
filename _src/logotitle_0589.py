# -*- coding: utf-8 -*-
"""0.58.9 Home spotlight: the clearlogo and the title text never show together. The title shows when the helper says
the logo file is gone (Window(Home).Property(aeon.sp2.nologo)); Kodi could still draw that logo from its texture
cache, so the title lay on top of it (Psycho Collection, Fused Glass). The logo now hides in that case too.
Repeatable; run from the skin folder."""
import io

P = '1080i/Includes_Aeon_Home.xml'
M = '<!-- 0.58.9 logotitle -->'
NOLOGO = ('![!String.IsEmpty(Window(Home).Property(aeon.sp2.nologo)) + [String.IsEqual(ListItem.Art(clearlogo),'
          'Window(Home).Property(aeon.sp2.nologo)) | String.IsEqual(ListItem.Art(tvshow.clearlogo),'
          'Window(Home).Property(aeon.sp2.nologo))]]')
t = io.open(P, encoding='utf-8', newline='').read()
if M not in t:
    i = t.index('<include name="Aeon_H_Spot2Item">')
    j = t.index('\n\t</include>', i)  # the include holds nested <include> tags
    part = t[i:j]
    v = ('<visible>!String.IsEqual(ListItem.DBType,album) + !Skin.HasSetting(aeon.nologos) + '
         '[!String.IsEmpty(ListItem.Art(clearlogo)) | !String.IsEmpty(ListItem.Art(tvshow.clearlogo)) | '
         '!String.IsEmpty(ListItem.Art(artist.clearlogo))]</visible>')
    assert part.count(v) == 1, part.count(v)
    part = part.replace(v, v[:-len('</visible>')] + ' + ' + NOLOGO + '</visible>' + M)
    io.open(P, 'w', encoding='utf-8', newline='').write(t[:i] + part + t[j:])
