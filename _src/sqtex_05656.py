# -*- coding: utf-8 -*-
"""0.56.56 Aeon / Aeon Glass hard edges: common/rect_outline_1.png and common/rect_square.png (Aeon's outline and focus
textures, used only in Aeon / Aeon Glass parts: buttons, keys, the guide's cells, dialogs) had ~5 px rounded corners
despite their names (seen on the Live TV "PVR & Live TV settings" button). Redrawn square from their middle row and
column (edge, fill and margin kept). The originals are kept as *_round.png. Repeatable."""
import os
import shutil
from PIL import Image

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media', 'common')
for n in ('rect_outline_1', 'rect_square'):
    src = os.path.join(M, n + '_round.png')
    if not os.path.exists(src):
        shutil.copy2(os.path.join(M, n + '.png'), src)
    im = Image.open(src).convert('RGBA')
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
    out.save(os.path.join(M, n + '.png'))
    print('sqtex: common/%s.png square' % n)
