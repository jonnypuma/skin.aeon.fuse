# -*- coding: utf-8 -*-
"""0.58.1 Fusion (Fused Glass style): side-by-side buttons get the "Edge + Frost" focus (user 2026-12-09, option G of
skin.glass/mockups/fusion-focus).

Fusion's focus texture fg/fgs_bar_dk.png is a faint dark fill (black 34 %) with a 5 px white left edge and a 1 px
grey hairline. In a vertical list the edge reads as a row marker; in a row of buttons it looks like one more divider,
so the focused button was hard to find. fg/fgs_bar_fr.png keeps the edge and the hairline and fills the cell with
frosted glass (white 25 %) instead. User 2026-12-09: on EVERY Fusion button, not only rows, so every
use of fg/fgs_bar_dk.png (buttons, list focus rows, letter jump, guide, menus; also inside $VAR values) becomes
fg/fgs_bar_fr.png, the Video and Music info pages included (the user asked for them). Idempotent: run again after any generator that writes Fusion buttons."""
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.dirname(HERE)
XML = os.path.join(SKIN, '1080i')
OLD, NEW = 'fg/fgs_bar_dk.png', 'fg/fgs_bar_fr.png'
KEEP = ()   # info pages included at the user's word (2026-12-09: "Yes, info pages too")


def texture():
    src = Image.open(os.path.join(SKIN, 'media', 'fg', 'fgs_bar_dk.png')).convert('RGBA')
    out = src.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if (r, g, b) == (0, 0, 0) and a > 0:          # the dark fill -> frosted glass
                px[x, y] = (255, 255, 255, 64)
    out.save(os.path.join(SKIN, 'media', 'fg', 'fgs_bar_fr.png'))


def main():
    texture()
    total = 0
    for f in sorted(os.listdir(XML)):
        if not f.endswith('.xml') or f in KEEP:
            continue
        path = os.path.join(XML, f)
        with io.open(path, encoding='utf-8', newline='') as fh:
            text = fh.read()
        n = text.count(OLD)
        if n:
            with io.open(path, 'w', encoding='utf-8', newline='') as fh:
                fh.write(text.replace(OLD, NEW))
            total += n
            print('%-28s %3d' % (f, n))
    print('total', total)


if __name__ == '__main__':
    main()
