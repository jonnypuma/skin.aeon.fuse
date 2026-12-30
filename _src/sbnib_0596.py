"""sbnib_0596.py [--undo]: the cursor of the 5 px scroll bars in Fused Glass and Fusion keeps its shape on short lists (0.59.6)

The user, 2026-12-30: "the scrollbar cursor in library views is weird looking for short lists. it looks like a pipette. it has stretched
ends which are not very pleasing. long lists it reduces to a diamond like shape which looks nice."
The cursor was fg/r8.png (a 32 px rounded square) with border 2: the 28 rows between, corner curve included, were stretched over the whole
cursor. fg/sbar5.png is drawn at its real width: a 3 px diamond tip and one full row inside the 4 px border, a straight body between.
At Kodi's smallest cursor (8 px) the two borders meet and give the same small diamond as before. sbar5h.png = the level bars.
Run after any generator that writes a library view (fg_lib.py writes the new one itself). Images added: rebuild Textures.xbt.
"""
import os, re, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XML = os.path.join(ROOT, '1080i', 'Includes_Fused.xml')
OLD, NEW = {'v': '2', 'h': '2'}, {'v': '0,4,0,4', 'h': '4,0,4,0'}
FILE = {'v': 'fg/sbar5.png', 'h': 'fg/sbar5h.png'}
TIP = [[0, 0, 255, 0, 0], [0, 125, 255, 125, 0], [118, 255, 255, 255, 118], [255] * 5]


def images():
    n = 16
    im = Image.new('RGBA', (5, n), (255, 255, 255, 0))
    for y in range(n):
        row = TIP[min(y, n - 1 - y, 3)]
        for x in range(5):
            im.putpixel((x, y), (255, 255, 255, row[x]))
    im.save(os.path.join(ROOT, 'media', FILE['v']), optimize=True)
    im.transpose(Image.ROTATE_90).save(os.path.join(ROOT, 'media', FILE['h']), optimize=True)


def main(undo):
    s = open(XML, encoding='utf-8', newline='').read()
    count = 0

    def bar(m):
        nonlocal count
        b, o = m.group(0), 'h' if '<orientation>horizontal' in m.group(0) else 'v'
        if undo:
            t = re.sub(r'(<texturesliderbar(?:focus)?) border="%s"([^>]*>)%s' % (re.escape(NEW[o]), re.escape(FILE[o])), r'\1 border="2"\2fg/r8.png', b)
        else:
            assert '<%s>5</%s>' % (('height',) * 2 if o == 'h' else ('width',) * 2) in b or 'fg/r8.png' not in b, b[:200]
            t = re.sub(r'(<texturesliderbar(?:focus)?) border="2"([^>]*>)fg/r8\.png', r'\1 border="%s"\2%s' % (NEW[o], FILE[o]), b)
        count += t != b
        return t
    t = re.sub(r'<control type="scrollbar"[^>]*>.*?</control>', bar, s, flags=re.S)
    # the gold line under a focused level bar (libbarsnav_05653.py), as wide as the bar and 5 px high
    line = r'(<height>5</height><texture) border="%s"([^>]*>)%s</texture>'
    a, b = ((NEW['h'], FILE['h']), ('2', 'fg/r8.png')) if undo else (('2', 'fg/r8.png'), (NEW['h'], FILE['h']))
    t, lines = re.subn(line % (re.escape(a[0]), re.escape(a[1])), r'\1 border="%s"\2%s</texture>' % b, t)
    if t != s:
        open(XML, 'w', encoding='utf-8', newline='').write(t)
    if not undo:
        images()
    print('bars changed:', count, '| lines:', lines, '| old cursor left:', len(re.findall(r'<texturesliderbar[^>]*>fg/r8\.png', t)))


if __name__ == '__main__':
    main('--undo' in sys.argv)
