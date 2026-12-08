"""0.57.1 addonall (user, canvas note 2026-12-06: "you also need an icon for ALL"): Kodi gives the add-on browser's
"All" entry DefaultFolder.png, which the add-on rows and panels do not draw, so it stood without an icon in every
style. Now: the rows of the Fused Glass style (FGS_AddonRow) and the generic rows / side panel (AG_RowIcon,
AG_RowIconLarge) show media/DefaultAddonsAll.png for addons://.../all; the Aeon styles' line-icon layer (Aeon_AddonTile)
stays empty for it (it drew a second glyph over the tile: "the last two layers look merged"; common/aeon_ab_all.png (both drawn by abicons_0571.py, Font Awesome table-cells-large: the layer-group glyph blurred its thin layers at panel size). Repeatable."""
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
ALL = '[String.StartsWith(ListItem.FolderPath,addons://) + String.EndsWith(ListItem.FolderPath,/all)]'
VAR = ('\t<variable name="AG_AddonIcon">\n\t\t<value condition="%s">DefaultAddonsAll.png</value>\n'
       '\t\t<value>$INFO[ListItem.Icon]</value>\n\t</variable>\n' % ALL)


def main():
    p = os.path.join(D, 'Includes_Views.xml')
    s = open(p, encoding='utf-8').read()
    if 'AG_AddonIcon' in s:
        print('already done')
        return
    a = s.index('\t<variable name="AG_RowIcon">')
    s = s[:a] + VAR + s[a:]
    for name in ('AG_RowIcon', 'AG_RowIconLarge'):
        a = s.index('<variable name="%s">' % name)
        b = s.index('</variable>', a)
        v = s[a:b]
        assert v.count('<value>$INFO[ListItem.Icon]</value>') == 1
        s = s[:a] + v.replace('<value>$INFO[ListItem.Icon]</value>', '<value condition="%s">DefaultAddonsAll.png</value>\n\t\t<value>$INFO[ListItem.Icon]</value>' % ALL) + s[b:]
    a = s.index('<include name="FGS_AddonRow">')
    b = s.index('
	</include>', a)
    t = s[a:b]
    n = t.count('>$INFO[ListItem.Icon]</texture>')
    t = t.replace('>$INFO[ListItem.Icon]</texture>', '>$VAR[AG_AddonIcon]</texture>')
    s = s[:a] + t + s[b:]
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print('FGS rows', n)
    p = os.path.join(D, 'Includes_Aeon_Sub.xml')
    s = open(p, encoding='utf-8').read()
    old = '<value condition="String.StartsWith(ListItem.FolderPath,addons://recently_updated)">common/aeon_ab_recent.png</value>'
    assert s.count(old) == 1
    s = s.replace(old, '<value condition="%s">common/aeon_ab_all.png</value>\n\t\t%s' % (ALL, old))
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print('Aeon tile ok')


if __name__ == '__main__':
    main()
