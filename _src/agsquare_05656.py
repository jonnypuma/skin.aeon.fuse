# -*- coding: utf-8 -*-
"""0.56.56 design language (user, 2026-11-20): Aeon Glass has hard edges for everything like Aeon, with glass panels
and a frosted rectangular highlight bar; never rounded. Square twins of the Fused Glass focus bars (fg/fxb_*.png, fg/fx_*.png) for
Aeon Glass's focus options, and of the Aeon Glass dialog panels (dialogs/panel_m / a / e / n.png, the
moods of AG_PanelTex: shadow + fill in one image): each pixel takes the middle column's value where the top/bottom edge is nearer, else the
middle row's, so edges, fill and the shadow margin stay and the corners turn square. Repeatable."""
import os
from PIL import Image

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media', 'fg')
for pre, n in [(p, n) for p in ('fxb', 'fx') for n in ('frost', 'outline', 'tight', 'pill')]:
    im = Image.open(os.path.join(M, '%s_%s.png' % (pre, n))).convert('RGBA')
    w, h = im.size
    col = [im.getpixel((w // 2, y)) for y in range(h)]
    row = [im.getpixel((x, h // 2)) for x in range(w)]
    out = Image.new('RGBA', (w, h))
    px = out.load()
    for y in range(h):
        dy = min(y, h - 1 - y)
        for x in range(w):
            dx = min(x, w - 1 - x)
            px[x, y] = col[y] if dy <= dx else row[x]
    out.save(os.path.join(M, '%s_%s_sq.png' % (pre, n)))
    print('agsquare: fg/%s_%s_sq.png' % (pre, n))


D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media', 'dialogs')
for n in ('m', 'a', 'e', 'n'):
    im = Image.open(os.path.join(D, 'panel_%s.png' % n)).convert('RGBA')
    w, h = im.size
    col = [im.getpixel((w // 2, y)) for y in range(h)]
    row = [im.getpixel((x, h // 2)) for x in range(w)]
    out = Image.new('RGBA', (w, h))
    px = out.load()
    for y in range(h):
        dy = min(y, h - 1 - y)
        for x in range(w):
            dx = min(x, w - 1 - x)
            px[x, y] = col[y] if dy <= dx else row[x]
    out.save(os.path.join(D, 'panel_%s_sq.png' % n))
    print('agsquare: dialogs/panel_%s_sq.png' % n)
