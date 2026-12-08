"""0.57.1 abicons (user, 2026-12-06: "please check the other styles that you are using correct download icon and not
the old mangled one"): the Aeon styles' add-on browser (AddonBrowser.xml, Aeon_AddonTile: the big icon for a folder
without art) still drew the 0.2x outline icons media/common/aeon_ab_*.png (the "mangled" outline cloud). They are now
the same Font Awesome Free 6 glyphs as the DefaultAddons*.png tiles of 0.56.10 (_src/addon_icons.py): white, solid,
on transparent, 256 px, the glyph about 180 px, centred. Run from anywhere. Repeatable."""
import os

from PIL import Image, ImageDraw, ImageFont

SKIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FONT = os.path.join(SKIN, '..', 'skin.arctic.fuse.3.ce-mod', 'fonts', 'fa-solid-900.ttf')
ICONS = {'aeon_ab_all.png': 0xf009,        # table-cells-large (All, user note 2026-12-06: "you also need an icon for ALL")
         'aeon_ab_mine.png': 0xf49e,       # box-open (My add-ons)
         'aeon_ab_recent.png': 0xf1da,     # clock-rotate-left (Recently updated)
         'aeon_ab_repo.png': 0xf0ed,       # cloud-arrow-down (Install from repository / all)
         'aeon_ab_running.png': 0xf04b,    # play (Running)
         'aeon_ab_search.png': 0xf002,     # magnifying-glass
         'aeon_ab_updates.png': 0xf021,    # arrows-rotate (Available updates)
         'aeon_ab_zip.png': 0xf1c6}        # file-zipper (Install from zip)
SIZE, GLYPH = 256, 180


def main():
    font = ImageFont.truetype(os.path.normpath(FONT), 600)
    for name, code in ICONS.items():
        g = Image.new('L', (900, 900), 0)
        ImageDraw.Draw(g).text((100, 100), chr(code), font=font, fill=255)
        g = g.crop(g.getbbox())
        sc = GLYPH / float(max(g.size))
        g = g.resize((max(1, int(round(g.width * sc))), max(1, int(round(g.height * sc)))), Image.LANCZOS)
        out = Image.new('RGBA', (SIZE, SIZE), (255, 255, 255, 0))
        alpha = Image.new('L', (SIZE, SIZE), 0)
        alpha.paste(g, ((SIZE - g.width) // 2, (SIZE - g.height) // 2))
        out.putalpha(alpha)
        out.save(os.path.join(SKIN, 'media', 'common', name), optimize=True)
        print(name, g.size)
    # the rows' tile for "All" (Kodi gives it DefaultFolder.png, which the add-on rows do not draw): addon_icons' tile
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import addon_icons
    cwd = os.getcwd()
    os.chdir(SKIN)
    try:
        addon_icons.tile(0xf009, os.path.join('media', 'DefaultAddonsAll.png'), ImageFont.truetype(os.path.normpath(FONT), 400))
    finally:
        os.chdir(cwd)
    print('DefaultAddonsAll.png')


if __name__ == '__main__':
    main()
