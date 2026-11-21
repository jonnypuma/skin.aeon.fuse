# -*- coding: utf-8 -*-
"""0.56.56 Aeon Glass artwork is square (user's canvas notes 2026-11-21 on the Aeon Glass information pages: "artwork has
rounded corners, instead of straight. fix"; design rule: Aeon Glass has hard edges everywhere). VidView_ArtImage rounded
the art whenever aeon.vglass was set (Aeon Glass and Fused Glass); the information page passed the same. Rounded now
only in Fused Glass (aeon.fglass), where Fusion's artwork stays rounded too. Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')


def rw(name, old, new):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    if new in s:
        return
    if s.count(old) != 1:
        raise SystemExit('agart: %s %d' % (name, s.count(old)))
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new))
    print('agart:', name)


def main():
    f = [x for x in os.listdir(D) if x.endswith('.xml') and '<include name="VidView_ArtImage">' in io.open(os.path.join(D, x), encoding='utf-8').read()][0]
    rw(f, '<param name="round">Skin.HasSetting(aeon.vglass)</param>', '<param name="round">Skin.HasSetting(aeon.fglass)</param>')
    rw('Includes_VideoInfo.xml', '<param name="round" value="Skin.HasSetting(aeon.vglass) | $EXP[Aeon_Fused]"/>',
       '<param name="round" value="Skin.HasSetting(aeon.fglass)"/>')


if __name__ == '__main__':
    main()
