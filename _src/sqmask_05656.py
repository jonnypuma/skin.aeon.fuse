# -*- coding: utf-8 -*-
"""0.56.56 Aeon / Aeon Glass hard edges: three fade masks have rounded corners (right for Fused Glass's rounded cards)
but were also used on the square Aeon / Aeon Glass cards, leaving a rounded dark corner inside a square hairline
(info page hero, the card fade of Pictures / Programs / add-ons / library views):
  aeon/mask_fade_card.png, aeon/mask_fade_wide.png (bottom corners), fg/mhero1160.png (right corners).
Square twins (*_sq.png) keep the fade profile (taken from the middle column / row). Each image using one of them:
  - visible only outside Fused Glass (!$EXP[Aeon_FGlass]) -> uses the twin
  - visible only in Fused Glass ($EXP[Aeon_FGlass]) -> unchanged
  - otherwise -> the original gets Skin.HasSetting(aeon.fglass), a copy with the twin !Skin.HasSetting(aeon.fglass)
Repeatable."""
import io
import os
import re

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = os.path.join(ROOT, '1080i')
MASKS = {'aeon/mask_fade_card.png': 'col', 'aeon/mask_fade_wide.png': 'col', 'fg/mhero1160.png': 'row'}


def sq(name):
    return name[:-4] + '_sq.png'


def twins():
    for name, how in MASKS.items():
        src = Image.open(os.path.join(ROOT, 'media', name)).convert('RGBA')
        w, h = src.size
        a = src.split()[3]
        out = Image.new('RGBA', (w, h), (255, 255, 255, 0))
        if how == 'col':                      # fade runs top to bottom: every column like the middle one
            line = a.crop((w // 2, 0, w // 2 + 1, h)).resize((w, h))
        else:                                 # fade runs left to right: every row like the middle one
            line = a.crop((0, h // 2, w, h // 2 + 1)).resize((w, h))
        out.putalpha(line)
        out.save(os.path.join(ROOT, 'media', sq(name)))


BLOCK = re.compile(r'<control type="image">(?:(?!<control).)*?</control>', re.S)


def fix(block):
    hit = [m for m in MASKS if 'diffuse="%s"' % m in block]
    if not hit or 'sqmask' in block:
        return block
    m = hit[0]
    if '!$EXP[Aeon_FGlass]' in block:
        return block.replace('diffuse="%s"' % m, 'diffuse="%s"' % sq(m)).replace('</control>', '<!-- sqmask -->\n</control>', 1)
    if '$EXP[Aeon_FGlass]' in block:
        return block
    orig = block.replace('</control>', '<visible>Skin.HasSetting(aeon.fglass)</visible><!-- sqmask -->\n</control>', 1)
    copy = block.replace('diffuse="%s"' % m, 'diffuse="%s"' % sq(m)).replace(
        '</control>', '<visible>!Skin.HasSetting(aeon.fglass)</visible><!-- sqmask: square twin -->\n</control>', 1)
    return orig + copy


def main():
    twins()
    for f in sorted(os.listdir(D)):
        if not f.endswith('.xml'):
            continue
        p = os.path.join(D, f)
        s = io.open(p, encoding='utf-8').read()
        if not any(m in s for m in MASKS):
            continue
        t = BLOCK.sub(lambda mo: fix(mo.group(0)), s)
        if t != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
            print('sqmask:', f)


if __name__ == '__main__':
    main()
