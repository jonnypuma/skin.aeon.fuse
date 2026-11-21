# -*- coding: utf-8 -*-
"""0.56.56 the Aeon / Aeon Glass player timeline (user's canvas notes, 2026-11-20: "player timeline, use gaps instead
of vertical lines to denote chapters. hard edged lines still, not rounded like Fused Glass"; then "Fused Glass does gaps
but they are rounded. just use that without rounded edges"). Fused Glass draws a block in the card colour (fg_gapcol)
over its bar at every chapter; here the same with square ends:
  - aeon/track_12_sq.png: the 12 px track with square ends (the pill track_12.png's middle column everywhere)
  - aeon/chgap_sq.png: a 6 px gap covering the track; aeon/chgap_sq_thin.png: 6 px over the information card's 2-4 px line
  - Includes_OSD_Aeon.xml (player controls, Aeon and Aeon Glass): track / fill textures square, chapter ticks -> gaps
  - Includes_Aeon_OSD.xml (the information card's line, not Fused Glass): ticks -> gaps
Repeatable."""
import io
import os
import re
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, '..', 'media', 'aeon')
D = os.path.join(HERE, '..', '1080i')


def textures():
    im = Image.open(os.path.join(M, 'track_12.png')).convert('RGBA')
    w, h = im.size
    col = [im.getpixel((w // 2, y)) for y in range(h)]
    out = Image.new('RGBA', (w, h))
    for y in range(h):
        for x in range(w):
            out.putpixel((x, y), col[y])
    out.save(os.path.join(M, 'track_12_sq.png'))
    gap = Image.new('RGBA', (6, 12), (255, 255, 255, 0))
    for y in range(1, 10):                       # covers the track rows (2-8) and their soft edge
        for x in range(6):
            gap.putpixel((x, y), (255, 255, 255, 255))
    gap.save(os.path.join(M, 'chgap_sq.png'))
    thin = Image.new('RGBA', (6, 12), (255, 255, 255, 0))
    for y in range(4, 8):                        # the 2 / 4 px line at the middle of the old 12 px tick
        for x in range(6):
            thin.putpixel((x, y), (255, 255, 255, 255))
    thin.save(os.path.join(M, 'chgap_sq_thin.png'))


def rw(name, fn):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    t = fn(s)
    if t != s:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
        print('aeongaps:', name)


def osd(s):
    # the seek bar block of the player controls: from the track image to the chapter ranges
    s = s.replace('colordiffuse="$VAR[AG_Line2]">aeon/track_12.png', 'colordiffuse="$VAR[AG_Line2]">aeon/track_12_sq.png')
    s = s.replace('colordiffuse="clear">aeon/track_12.png', 'colordiffuse="clear">aeon/track_12_sq.png')
    s = s.replace('colordiffuse="$VAR[AG_Accent]">aeon/track_12.png', 'colordiffuse="$VAR[AG_Accent]">aeon/track_12_sq.png')
    s = re.sub(r'(<control type="ranges">\s*<left>0</left>\s*)<top>-6</top>(\s*<width>dlosd_track_w</width>\s*)<height>24</height>'
               r'(\s*<texturebg>osd/slider_bg\.png</texturebg>\s*<lefttexture />\s*<midtexture subpixel="true" />\s*)'
               r'<righttexture subpixel="true" colordiffuse="\$VAR\[AG_Ink2\]">osd/tick\.png</righttexture>',
               r'\1<top>-6</top>\2<height>12</height>\3<righttexture subpixel="true" colordiffuse="ff000000">aeon/chgap_sq.png</righttexture>', s)
    return s


def card(s):
    # Kodi draws range ends half their height (6 px) below the control's top: -11 puts the gap on the 2-4 px line
    s = s.replace('<righttexture subpixel="true" colordiffuse="99ffffff">aeon/seek_tick.png</righttexture>',
                  '<righttexture subpixel="true" colordiffuse="ff000000">aeon/chgap_sq_thin.png</righttexture>')
    return re.sub(r'<top>-5</top>(<width>\$PARAM\[width\]</width><height>12</height>\s*<texturebg></texturebg><lefttexture />'
                  r'<midtexture subpixel="true" />\s*<righttexture subpixel="true" colordiffuse="fg_gapcol">aeon/chgap_sq_thin\.png)',
                  r'<top>-11</top>\1', s)


def _unused(s):
    return s.replace('<righttexture subpixel="true" colordiffuse="99ffffff">aeon/seek_tick.png</righttexture>',
                     '<righttexture subpixel="true" colordiffuse="ff000000">aeon/chgap_sq_thin.png</righttexture>')


if __name__ == '__main__':
    textures()
    rw('Includes_OSD_Aeon.xml', osd)
    rw('Includes_Aeon_OSD.xml', card)
