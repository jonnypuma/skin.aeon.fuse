# -*- coding: utf-8 -*-
"""0.56.59 fpsbits: Frame rate and Bit depth media info chips (the user, 2026-11-17 review and 2026-11-28 "yes, add").
Both come from the media info sidecar (helper MediaInfoSidecar: aeon.mi.fps "23.976 fps", aeon.mi.bitdepth "10-bit";
Kodi's library has neither) and are switched in Skin settings > Media info chips like the other sidecar chips (off
by default: aeon.chip.fps / aeon.chip.bitdepth; helper chips.py). Wherever the 3D sidecar chip is (library views,
widgets, Home spotlights, the information page; 58 chip buttons), a Frame rate and a Bit depth chip follow it, keeping
its look, theme condition and place gate; the Aeon / Aeon Glass text line (Aeon_TxSide) gets them after 3D. Strings
32822 / 32823 in all languages. Run after sidechips_05653.py / sidetext_05653.py. Repeatable."""
import glob
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', '1080i')
LANG = os.path.join(HERE, '..', 'language')
MARK = '<!-- 0.56.59 fpsbits -->'
BTN = re.compile(r'<control type="button">(?:(?!<control).)*?aeon\.chip\.3d(?:(?!<control).)*?</control>', re.S)
SEP = '  •  '
NEW = [('fps', 'Window(Home).Property(aeon.mi.fps)'), ('bitdepth', 'Window(Home).Property(aeon.mi.bitdepth)')]
STRINGS = {  # 32822 Frame rate (sidecar), 32823 Bit depth (sidecar)
    'en_gb': ('Frame rate (sidecar)', 'Bit depth (sidecar)'), 'cs_cz': ('Snímková frekvence (sidecar)', 'Bitová hloubka (sidecar)'),
    'da_dk': ('Billedfrekvens (sidecar)', 'Bitdybde (sidecar)'), 'de_de': ('Bildrate (Sidecar)', 'Farbtiefe (Sidecar)'),
    'el_gr': ('Ρυθμός καρέ (sidecar)', 'Βάθος bit (sidecar)'), 'es_es': ('Velocidad de fotogramas (sidecar)', 'Profundidad de bits (sidecar)'),
    'fi_fi': ('Kuvataajuus (sidecar)', 'Bittisyvyys (sidecar)'), 'fr_fr': ("Fréquence d'images (sidecar)", 'Profondeur de bits (sidecar)'),
    'hu_hu': ('Képkockasebesség (sidecar)', 'Bitmélység (sidecar)'), 'it_it': ('Frequenza fotogrammi (sidecar)', 'Profondità di bit (sidecar)'),
    'ja_jp': ('フレームレート（サイドカー）', 'ビット深度（サイドカー）'), 'ko_kr': ('프레임 속도(사이드카)', '비트 심도(사이드카)'),
    'nb_no': ('Bildefrekvens (sidecar)', 'Bitdybde (sidecar)'), 'nl_nl': ('Beeldsnelheid (sidecar)', 'Bitdiepte (sidecar)'),
    'pl_pl': ('Liczba klatek (sidecar)', 'Głębia bitowa (sidecar)'), 'pt_br': ('Taxa de quadros (sidecar)', 'Profundidade de bits (sidecar)'),
    'pt_pt': ('Taxa de fotogramas (sidecar)', 'Profundidade de bits (sidecar)'), 'ru_ru': ('Частота кадров (sidecar)', 'Глубина цвета (sidecar)'),
    'sv_se': ('Bildfrekvens (sidecar)', 'Bitdjup (sidecar)'), 'tr_tr': ('Kare hızı (sidecar)', 'Bit derinliği (sidecar)'),
    'uk_ua': ('Частота кадрів (sidecar)', 'Глибина кольору (sidecar)'), 'zh_cn': ('帧率（附属文件）', '位深（附属文件）'),
    'zh_tw': ('影格率（附屬檔案）', '位元深度（附屬檔案）')}


def clone(btn, key, info):
    x = btn.replace('aeon.mi.3d', 'aeon.mi.%s' % key)
    x = x.replace('aeon.chip.3d', 'aeon.chip.%s' % key)
    x = re.sub(r'<label>.*?</label>', '<label>[UPPERCASE]$INFO[%s][/UPPERCASE]</label>' % info, x, count=1, flags=re.S)
    return x


def chips():
    n = 0
    for p in glob.glob(os.path.join(D, '*.xml')):
        s = io.open(p, encoding='utf-8').read()
        if 'aeon.chip.3d' not in s or 'aeon.chip.fps' in s:
            continue
        out, last = [], 0
        for m in BTN.finditer(s):
            out.append(s[last:m.end()])
            for key, info in NEW:
                out.append(clone(m.group(0), key, info))
            last = m.end()
            n += 1
        out.append(s[last:])
        t = ''.join(out)
        # the Aeon text line: two more parts after 3D
        if '<variable name="Aeon_TxSide_3d">' in t:
            v = ''.join('\t<variable name="Aeon_TxSide_%s"><value condition="Skin.HasSetting(aeon.chip.%s)">$INFO[%s,%s,]</value></variable>%s\n'
                        % (k, k, i, SEP, MARK) for k, i in NEW)
            a = t.index('<variable name="Aeon_TxSide_3d">')
            b = t.index('\n', a) + 1
            t = t[:b] + v + t[b:]
            assert t.count('$VAR[Aeon_TxSide_3d]') >= 1
            t = t.replace('$VAR[Aeon_TxSide_3d]', '$VAR[Aeon_TxSide_3d]$VAR[Aeon_TxSide_fps]$VAR[Aeon_TxSide_bitdepth]')
        io.open(p, 'w', encoding='utf-8', newline='').write(t)
    return n


def strings():
    for code, (fr, bd) in STRINGS.items():
        p = os.path.join(LANG, 'resource.language.%s' % code, 'strings.po')
        s = io.open(p, encoding='utf-8').read()
        if '"#32822"' in s:
            continue
        en = STRINGS['en_gb']
        add = ''
        for sid, eng, tr in ((32822, en[0], fr), (32823, en[1], bd)):
            add += '\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (sid, eng, '' if code == 'en_gb' else tr)
        s = s.rstrip('\n') + '\n' + add
        io.open(p, 'w', encoding='utf-8', newline='').write(s)


if __name__ == '__main__':
    print('chips after %d 3D chips' % chips())
    strings()
    print('ok')
