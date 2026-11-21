# -*- coding: utf-8 -*-
"""0.56.56 the ported Live TV pages in Aeon / Aeon Glass (pvrport): PVRP_e40, the square stand-in for Fusion's 40 px
outline, was common/aeon_outline_sq.png (32 px) sliced with border="40" - more than half the image, so Kodi stretched it
into notches and bands (the Search summary row, 2026-11-21). A 96 px square outline with the same 2 px edge
(common/outline_sq_96.png) takes any border up to 48. Repeatable."""
import io
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
P = os.path.join(ROOT, '1080i', 'Includes_Misc.xml')
PNG = os.path.join(ROOT, 'media', 'common', 'outline_sq_96.png')


def texture():
    n, e = 96, 2
    im = Image.new('RGBA', (n, n), (255, 255, 255, 0))
    for x in range(n):
        for y in range(n):
            if x < e or y < e or x >= n - e or y >= n - e:
                im.putpixel((x, y), (255, 255, 255, 255))
    im.save(PNG)


def main():
    texture()
    s = io.open(P, encoding='utf-8').read()
    i = s.index('<variable name="PVRP_e40">')
    j = s.index('</variable>', i)
    b = s[i:j]
    if 'outline_sq_96.png' in b:
        return
    assert 'common/aeon_outline_sq.png' in b
    s = s[:i] + b.replace('common/aeon_outline_sq.png', 'common/outline_sq_96.png') + s[j:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('sqoutline: Includes_Misc.xml')


if __name__ == '__main__':
    main()
