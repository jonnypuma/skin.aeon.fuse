# -*- coding: utf-8 -*-
"""0.58.1 Fusion (Fused Glass style): side-by-side buttons get the "Edge + Frost" focus (user 2026-12-09, option G of
skin.glass/mockups/fusion-focus).

Fusion's focus texture fg/fgs_bar_dk.png is a faint dark fill (black 34 %) with a 5 px white left edge and a 1 px
grey hairline. In a vertical list the edge reads as a row marker; in a row of buttons it looks like one more divider,
so the focused button was hard to find. fg/fgs_bar_fr.png keeps the edge and the hairline and fills the cell with
frosted glass (white 25 %) instead. User 2026-12-09: on EVERY Fusion button, not only rows, so every
use of fg/fgs_bar_dk.png (buttons, list focus rows, letter jump, guide, menus; also inside $VAR values) becomes
fg/fgs_bar_fr.png, the Video and Music info pages included (the user asked for them). Idempotent: run again after any generator that writes Fusion buttons.

0.59.0 (user 2026-12-23: "Yes, do it"): fg/fgs_bar.png, the older bar with the edge and the hairline but NO fill, was
missed by 0.58.1. Its focus uses (file manager, event log, profiles, playlists, playlist editor, add source, file
browser, Skin settings' categories and the Home / context menu editors, TV guide tools, channel lists, strip player)
take the frosted bar too. Its uses tinted 40ffffff stay: they mark the row a list was left on, without the focus.
fgs_bar_dk.png is no longer in media/ (0.58.9), so the frosted picture is kept as it is.
The focused row's text in the file manager and the playlist editor was toned for the dark ground (name 80 % white,
size / length 40 %): on the lighter bar it gets the event log's inks (100 % / 80 %).
The strip player (1177) kept Fused Glass's rounded band and a 6 px gap round the bar, which the fill made visible: in
Fusion the band is square and the bar fills its cell.
Three bars were plain white whatever Gold focus accent said: a channel's programme list over live TV (PVR_FocCol), the
categories of Kodi's settings (FGS_CatBarCol) and the guide's focused programme (FGE_Bar). They follow it like every
other bar. (The library, its A-Z letters included, keeps Fused Glass's own white highlights in Fusion.)"""
import io
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.dirname(HERE)
XML = os.path.join(SKIN, '1080i')
OLD, NEW = 'fg/fgs_bar_dk.png', 'fg/fgs_bar_fr.png'
FAINT = 'fg/fgs_bar.png'
MARK = 'colordiffuse="40ffffff"'       # the unfocused "you were here" mark keeps the unfilled bar
FAINT_RE = re.compile(r'(<(\w+)([^<>]*)>)' + re.escape(FAINT) + r'(?=</\2>)')
KEEP = ()   # info pages included at the user's word (2026-12-09: "Yes, info pages too")


def texture():
    dark = os.path.join(SKIN, 'media', 'fg', 'fgs_bar_dk.png')
    if not os.path.exists(dark):
        return
    src = Image.open(dark).convert('RGBA')
    out = src.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if (r, g, b) == (0, 0, 0) and a > 0:          # the dark fill -> frosted glass
                px[x, y] = (255, 255, 255, 64)
    out.save(os.path.join(SKIN, 'media', 'fg', 'fgs_bar_fr.png'))


def frost(m):
    return m.group(0) if MARK in m.group(3) else m.group(1) + NEW


def inks(text):
    for page in ('FGS_FileManager', 'FGS_PlaylistEditor'):
        a = text.find('<include name="%s">' % page)
        z = text.find('<!-- end %s -->' % page, a)
        if a < 0 or z < 0:
            continue
        part = re.sub(r'<focusedlayout.*?</focusedlayout>', lambda m: m.group(0)
                      .replace('<textcolor>ccffffff</textcolor><label>$INFO[ListItem.Label]<',
                               '<textcolor>ffffffff</textcolor><label>$INFO[ListItem.Label]<')
                      .replace('<textcolor>ccffffff</textcolor><label>$VAR[Music_ItemLabel]<',
                               '<textcolor>ffffffff</textcolor><label>$VAR[Music_ItemLabel]<')
                      .replace('<textcolor>66ffffff</textcolor><label>$INFO[ListItem.Label2]<',
                               '<textcolor>ccffffff</textcolor><label>$INFO[ListItem.Label2]<'),
                      text[a:z], flags=re.S)
        text = text[:a] + part + text[z:]
    return text


def tint(text):
    """the bars that were plain white in Fusion take its bar tint (white, or gold with Gold focus accent)"""
    for old, new in (
            ('<variable name="PVR_FocCol"><value condition="$EXP[FGS]">ffffffff</value>',
             '<variable name="PVR_FocCol"><value condition="$EXP[FGS]">$VAR[FGS_FocusTint]</value>'),
            ('<variable name="FGS_CatBarCol"><value condition="ControlGroup(5).HasFocus">59ffffff</value><value>ffffffff</value>',
             '<variable name="FGS_CatBarCol"><value condition="ControlGroup(5).HasFocus">59ffffff</value><value>$VAR[FGS_FocusTint]</value>'),
            ('<variable name="FGE_Bar"><value condition="$EXP[FGS] + Control.HasFocus(50)">ffffffff</value>',
             '<variable name="FGE_Bar"><value condition="$EXP[FGS] + Control.HasFocus(50)">$VAR[FGS_FocusTint]</value>')):
        text = text.replace(old, new)
    return text


def strip(text):
    """Custom_1177_StripPlayer.xml: the bar over the whole 160 x 150 cell, on a square band"""
    bar = re.compile(r'<left>(\d+)</left><top>606</top><width>148</width><height>138</height>(<texture[^<>]*>' + re.escape(NEW) + ')')
    text = bar.sub(lambda m: '<left>%d</left><top>600</top><width>160</width><height>150</height>%s' % (int(m.group(1)) - 6, m.group(2)), text)
    band = '<top>600</top><width>800</width><height>150</height>'
    text = text.replace(band + '<texture colordiffuse="0fffffff">common/white.png</texture><visible>!$EXP[Aeon_FGlass]</visible>',
                        band + '<texture colordiffuse="0fffffff">common/white.png</texture><visible>!$EXP[Aeon_FGlass] | $EXP[FGS]</visible>')
    return text.replace(band + '<texture border="16" colordiffuse="0fffffff">fg/r16.png</texture><visible>$EXP[Aeon_FGlass]</visible>',
                        band + '<texture border="16" colordiffuse="0fffffff">fg/r16.png</texture><visible>$EXP[Aeon_FGlass] + !$EXP[FGS]</visible>')


def main():
    texture()
    total = 0
    for f in sorted(os.listdir(XML)):
        if not f.endswith('.xml') or f in KEEP:
            continue
        path = os.path.join(XML, f)
        with io.open(path, encoding='utf-8', newline='') as fh:
            text = fh.read()
        new = FAINT_RE.sub(frost, text.replace(OLD, NEW))
        n = new.count(NEW) - text.count(NEW)
        new = tint(strip(inks(new)))
        if new != text:
            with io.open(path, 'w', encoding='utf-8', newline='') as fh:
                fh.write(new)
            total += n
            print('%-28s %3d' % (f, n))
    print('total', total)


if __name__ == '__main__':
    main()
