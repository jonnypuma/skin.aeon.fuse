"""0.59.4: the settings arrows of Fusion and Aeon Glass: the arrow in focus is filled with gold, with a dark arrow in it.

The user, 2026-12-30: "the outline turns white and brighter for the arrow in focus but it's quite difficult to notice with
the frosted bar background. perhaps the active arrow should have a gold infill". It is the gold of the On switch in the same
rows (fg_mark), in every accent, so it is not tied to Gold focus accent.

Aeon Glass has a frosted bar too, with bare arrows, white next to a fainter white (the user, asked: "Aeon Glass too"): there it is
a square gold box, the size the arrow had, so no text moves (common/aeon_spin_on.png, include AG_SpinTex as the first line of
every arrow row Aeon Glass can show). Aeon has dark on grey on its white bar and Fused Glass a white bar: not changed.

Writes media/fg/fgs_spin_up_on.png / fgs_spin_down_on.png (the halves of fgs_round2_05630.py, filled) and the two focus
textures of FGS_SpinTex, the one include behind every spin value in Fusion. Safe to run again; run it after fgs_round2_05630.py.
"""
import os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H, S = 40, 32, 8                                   # size on screen; drawn 8 times larger, saved 2 times larger
INK = (15, 17, 21, 255)                               # the On switch's knob


def half(side, up):
    from PIL import Image, ImageDraw
    big = Image.new('RGBA', (W * S, H * S), (255, 255, 255, 0))
    d = ImageDraw.Draw(big)
    box = (0, 0, W * S * 2, H * S - 1) if side == 'left' else (-W * S, 0, W * S - 1, H * S - 1)
    d.rounded_rectangle(box, radius=H * S // 2, fill=(255, 255, 255, 255))
    cx, cy, k = W * S // 2 + (S if side == 'left' else -S), H * S // 2, 6 * S      # the same arrow as at rest
    s = 1 if up else -1
    d.line([(cx - k, cy + s * k // 2), (cx, cy - s * k // 2), (cx + k, cy + s * k // 2)], fill=INK, width=int(2.6 * S), joint='curve')
    return big.resize((W * 2, H * 2), Image.LANCZOS)


def pictures():
    for name, side, up in (('down', 'left', False), ('up', 'right', True)):
        im, p = half(side, up), 'media/fg/fgs_spin_%s_on.png' % name
        from PIL import Image
        if not os.path.exists(p) or Image.open(p).convert('RGBA').tobytes() != im.tobytes():
            im.save(p)


def include():
    p = '1080i/Includes_Fused.xml'
    t = open(p, encoding='utf-8', newline='').read()
    m = re.search(r'<include name="FGS_SpinTex">.*?</include>', t, re.S)
    new = m.group(0)
    for n in ('up', 'down'):
        new, k = re.subn(r'<texture%sfocus [^>]*>[^<]*</texture%sfocus>' % (n, n),
                         '<texture%sfocus colordiffuse="fg_mark">fg/fgs_spin_%s_on.png</texture%sfocus>' % (n, n, n), new)
        assert k == 1, (n, k)
    if new != m.group(0):
        open(p, 'w', encoding='utf-8', newline='').write(t[:m.start()] + new + t[m.end():])
        print('FGS_SpinTex: gold fill')


GLASS = 'Skin.HasSetting(aeon.vglass) + !Skin.HasSetting(aeon.fglass)'
LINE = '<include condition="%s">AG_SpinTex</include>' % GLASS
TEX = '''	<!-- 0.59.4 fgsspin_0594: Aeon Glass, the settings arrow in focus: a gold box with a dark arrow -->
	<include name="AG_SpinTex">
		<textureupfocus colordiffuse="fg_mark">common/aeon_spin_on.png</textureupfocus>
		<texturedownfocus colordiffuse="fg_mark" flipx="true">common/aeon_spin_on.png</texturedownfocus>
	</include>
'''
# file: the includes whose arrow rows Aeon Glass can show
ROWS = {'Includes_Aeon_Menu.xml': ['Aeon_SettingTemplates'], 'Includes_Settings.xml': ['AG_SettingTemplates_c'],
        'Includes_FGSWin.xml': ['PVRChMgr_PageClassic', 'GuideSearch_Classic']}


def glass():
    from PIL import Image
    arrow = Image.open('media/icons/chevron_right.png').convert('RGBA')
    im = Image.new('RGBA', arrow.size, (255, 255, 255, 255))
    x0, y0, x1, y1 = arrow.getbbox()
    ink = Image.new('RGBA', arrow.size, INK)
    ink.putalpha(arrow.split()[3])
    ink = ink.crop((x0, y0, x1, y1))
    im.alpha_composite(ink, ((im.width - ink.width) // 2, (im.height - ink.height) // 2))
    p = 'media/common/aeon_spin_on.png'
    if not os.path.exists(p) or Image.open(p).convert('RGBA').tobytes() != im.tobytes():
        im.save(p)
    n = 0
    for f, names in ROWS.items():
        p = '1080i/' + f
        t = old = open(p, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in t else '\n'
        for name in names:
            i = t.index('<include name="%s">' % name)
            j = re.compile(r'<include name="').search(t, i + 5)
            j = j.start() if j else len(t)
            def row(m):
                nonlocal n
                n += 1
                return m.group(0) if m.group(3) else m.group(1) + m.group(2) + LINE + m.group(2)
            part = re.sub(r'(<control type="spincontrolex" id="\d+">)(\s*)(<include condition="[^"]*">AG_SpinTex</include>)?', row, t[i:j])
            t = t[:i] + part + t[j:]
        if f == 'Includes_Settings.xml' and 'name="AG_SpinTex"' not in t:
            i = t.index('<include name="AG_SettingTemplates_c">')
            i = t.rindex('\n', 0, i) + 1
            t = t[:i] + TEX.replace('\n', nl) + t[i:]
        if t != old:
            open(p, 'w', encoding='utf-8', newline='').write(t)
            print(f, 'gold arrow for Aeon Glass')
    assert n == 8, n


pictures()
include()
glass()
