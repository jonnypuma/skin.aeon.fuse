"""0.58.10 / helper 0.3.147: the aspect ratio chip and text show the REAL ratio when Curator measured it.

Kodi's ListItem.VideoAspect is the encoded frame (a 2.39 film in a 16:9 frame with bars says 1.78). Curator 5.1.6 writes
<real_aspect> (+ <real_aspect_alt> for IMAX films that switch) into <name>.cmm_mediainfo.xml; the helper publishes it as
Window(Home).Property(aeon.mi.aspect) ("2.40", or "2.40 / 1.90") for the item in focus, like every other sidecar value
(Skin settings > Details > Media info from sidecars, aeon.mi.sidecar).

Every place that SHOWS the ratio ($INFO[<prefix>ListItem.VideoAspect<,pre,post>]) becomes $VAR[Aeon_RA_<id>_<fmt>]:
the sidecar value while aeon.mi.path is that item's file, else Kodi's value. Visibility conditions stay on Kodi's value.
The variables live in one block at the end of Includes_Aeon_Sub.xml; a re-run rebuilds the block from the $VAR uses,
so it never rewrites its own fallback (no self-referencing $VAR). Run AFTER endchips_0580 (its EP_VideoAspect*
variables hold sinks) and after any view generator that writes aspect labels."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.path.join(HERE, '..', '1080i')
HOME = os.path.join(XML, 'Includes_Aeon_Sub.xml')
START, END = '<!-- realaspect_05810 start -->', '<!-- realaspect_05810 end -->'
FMTS = {'': 'b', ',,:1': 'r', ',  ·  ,:1': 'd'}
SINK = re.compile(r'\$INFO\[(?:Container\((\d+)\)\.)?ListItem\.VideoAspect((?:,[^\]]*)?)\]')
USE = re.compile(r'\$VAR\[Aeon_RA_(LI|\d+)_([brd])\]')


def var(cid, fk):
    fmt = {v: k for k, v in FMTS.items()}[fk]
    pre = '' if cid == 'LI' else 'Container(%s).' % cid
    on = ('Skin.HasSetting(aeon.mi.sidecar) + !String.IsEmpty(Window(Home).Property(aeon.mi.aspect)) + '
          'String.IsEqual(Window(Home).Property(aeon.mi.path),%sListItem.FileNameAndPath)' % pre)
    # the bare ListItem one sits in the fixed-width row chips (EP_VideoAspect, chipfit 60 / 64 px): the main ratio only
    prop = 'aeon.mi.aspect.main' if (cid, fk) == ('LI', 'b') else 'aeon.mi.aspect'
    return ('\t<variable name="Aeon_RA_%s_%s">\n'
            '\t\t<value condition="%s">$INFO[Window(Home).Property(%s)%s]</value>\n'
            '\t\t<value>$INFO[%sListItem.VideoAspect%s]</value>\n'
            '\t</variable>\n') % (cid, fk, on, prop, fmt, pre, fmt or ',,')
    # ',,' (empty prefix / postfix, same text): endchips_0580 turns a bare $INFO[...VideoAspect] into $VAR[EP_VideoAspect*],
    # and EP_VideoAspect* already points here, so a bare fallback would become a $VAR loop (Kodi 22 segfault) on its re-run


ROW_ON = ('Skin.HasSetting(aeon.mi.sidecar) + !String.IsEmpty(Window(Home).Property(aeon.mi.aspect.main)) + '
          'String.IsEqual(Window(Home).Property(aeon.mi.path),ListItem.FileNameAndPath)')
FUSED = os.path.join(XML, 'Includes_Fused.xml')


def chipfit():
    """0.57.7 chipfit sizes the row's aspect chip (and slides the chips after it) by Kodi's ratio: 1.xx 60 px, 2.xx 64 px.
    The two class expressions follow the sidecar ratio while it is this row's (visibility: read every frame).
    Re-run after chipfit (it writes these expressions again)."""
    text = open(FUSED, encoding='utf-8').read()
    for width, first in (('60', '1'), ('64', '2')):
        m = re.search(r'<expression name="FG_CfAspR_%s">(.*?)</expression>' % width, text)
        if not m or '$EXP[Aeon_RAOn_LI]' in m.group(1):
            continue
        new = ('[![$EXP[Aeon_RAOn_LI]] + [%s]] | [$EXP[Aeon_RAOn_LI] + '
               'String.StartsWith(Window(Home).Property(aeon.mi.aspect.main),%s)]' % (m.group(1), first))
        text = text[:m.start(1)] + new + text[m.end(1):]
        print('  FG_CfAspR_%s follows the sidecar' % width)
    open(FUSED, 'w', encoding='utf-8', newline='\n').write(text)


def main():
    home = open(HOME, encoding='utf-8').read()
    if START in home:                                   # rebuilt below from the $VAR uses
        home = home[:home.index(START) - 1] + home[home.index(END) + len(END) + 1:]
        open(HOME, 'w', encoding='utf-8', newline='\n').write(home)
    uses, changed = set(), 0
    for name in sorted(os.listdir(XML)):
        if not name.endswith('.xml'):
            continue
        path = os.path.join(XML, name)
        text = open(path, encoding='utf-8').read()

        def swap(m):
            fmt = m.group(2) or ''
            if fmt not in FMTS:
                raise SystemExit('unknown aspect format %r in %s' % (fmt, name))
            return '$VAR[Aeon_RA_%s_%s]' % (m.group(1) or 'LI', FMTS[fmt])
        new, n = SINK.subn(swap, text)
        uses.update(USE.findall(new))
        if n:
            open(path, 'w', encoding='utf-8', newline='\n').write(new)
            changed += n
            print('  %s: %d' % (name, n))
    home = open(HOME, encoding='utf-8').read()
    block = (START + '\n' + '\t<expression name="Aeon_RAOn_LI">%s</expression>\n' % ROW_ON +
             ''.join(var(c, f) for c, f in sorted(uses)) + '\t' + END + '\n')
    i = home.rindex('</includes>')
    home = home[:i] + '\t' + block + home[i:]
    open(HOME, 'w', encoding='utf-8', newline='\n').write(home)
    print('%d places changed now, %d variables' % (changed, len(uses)))
    chipfit()


if __name__ == '__main__':
    main()
