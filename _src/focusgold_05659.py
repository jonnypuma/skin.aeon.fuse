# -*- coding: utf-8 -*-
"""0.56.59 focusgold: Skin settings > Theme & style > Gold focus accent (row 9508, Skin.HasSetting(aeon.focusgold),
off = white; shown in the Fusion style only). The user's canvas note (board 12, Fusion browse, 2026-11-28): "here we
use a gold accent instead of white on focus bar for the OK button. maybe that should be an option for user to use
either gold accented or white accented focus bar? we have to be consistent in any case."; 2026-11-29: "Add the
choice".
Fusion's focus bar (fg/fgs_bar.png, fg/fgs_bar_dk.png, $VAR[FGS_Aeon_MenuFocusTex]) takes $VAR[FGS_FocusTint]
(white, or the gold accent fg_mark), and the main-action mark that was always gold (24e8b04b, the OK button resting)
takes $VAR[FGS_PrimaryTint] (white or gold to match), so the style is one colour either way.
Strings 32833 (row) / 32834 (help) in all languages. Run after the generators that write Fusion focus textures
(fgswin, fgs_*), then ok_only.py. Repeatable."""
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import settings_rows as sr  # noqa: E402

D = os.path.join(HERE, '..', '1080i')
LANG = os.path.join(HERE, '..', 'language')
P = os.path.join(D, 'SkinSettings.xml')
SET = os.path.join(D, 'Includes_Settings.xml')
RID, AFTER, TEMPLATE = 9508, 9798, 9726
ON = 'Skin.HasSetting(aeon.focusgold)'
STR = {
    'en_gb': ('Gold focus accent', 'Fusion: the focus bars and the main button\'s mark in the gold accent instead of white.'),
    'cs_cz': ('Zlatý akcent výběru', 'Fusion: pruhy výběru a značka hlavního tlačítka ve zlatém akcentu místo bílé.'),
    'da_dk': ('Guld-fokusaccent', 'Fusion: fokusbjælker og hovedknappens mærke i guldaccenten i stedet for hvid.'),
    'de_de': ('Goldener Fokusakzent', 'Fusion: Fokusbalken und die Markierung der Haupttaste im Goldakzent statt Weiß.'),
    'el_gr': ('Χρυσή έμφαση εστίασης', 'Fusion: οι μπάρες εστίασης και η σήμανση του κύριου κουμπιού σε χρυσό αντί για λευκό.'),
    'es_es': ('Acento dorado del foco', 'Fusion: las barras de foco y la marca del botón principal en dorado en lugar de blanco.'),
    'fi_fi': ('Kultainen valinnan korostus', 'Fusion: valintapalkit ja päänapin merkki kultaisella korostuksella valkoisen sijaan.'),
    'fr_fr': ('Accent doré du focus', 'Fusion : les barres de focus et la marque du bouton principal en doré au lieu de blanc.'),
    'hu_hu': ('Arany kijelölési kiemelés', 'Fusion: a kijelölősávok és a fő gomb jelölése arany kiemeléssel fehér helyett.'),
    'it_it': ('Accento oro del focus', 'Fusion: le barre di focus e il segno del pulsante principale in oro invece che bianco.'),
    'ja_jp': ('フォーカスをゴールドに', 'Fusion: フォーカスバーとメインボタンの印を白ではなくゴールドで表示します。'),
    'ko_kr': ('골드 포커스 강조', 'Fusion: 포커스 막대와 주 버튼 표시를 흰색 대신 골드로 표시합니다.'),
    'nb_no': ('Gull fokusaksent', 'Fusion: fokuslinjene og hovedknappens merke i gullaksent i stedet for hvitt.'),
    'nl_nl': ('Gouden focusaccent', 'Fusion: de focusbalken en het teken van de hoofdknop in goud in plaats van wit.'),
    'pl_pl': ('Złoty akcent zaznaczenia', 'Fusion: paski zaznaczenia i znacznik głównego przycisku w złocie zamiast bieli.'),
    'pt_br': ('Destaque dourado do foco', 'Fusion: as barras de foco e a marca do botão principal em dourado em vez de branco.'),
    'pt_pt': ('Destaque dourado do foco', 'Fusion: as barras de foco e a marca do botão principal em dourado em vez de branco.'),
    'ru_ru': ('Золотой акцент фокуса', 'Fusion: полосы фокуса и метка главной кнопки золотым вместо белого.'),
    'sv_se': ('Guld fokusaccent', 'Fusion: fokusfälten och huvudknappens markering i guld i stället för vitt.'),
    'tr_tr': ('Altın odak vurgusu', 'Fusion: odak çubukları ve ana düğmenin işareti beyaz yerine altın renginde.'),
    'uk_ua': ('Золотий акцент фокусу', 'Fusion: смуги фокусу та позначка головної кнопки золотим замість білого.'),
    'zh_cn': ('金色焦点强调', 'Fusion：焦点条和主按钮标记使用金色而不是白色。'),
    'zh_tw': ('金色焦點強調', 'Fusion：焦點條與主按鈕標記使用金色而非白色。')}
VARS = ('\t<!-- 0.56.59 focusgold: Fusion\'s focus bar and main-action mark, white or the gold accent -->\n'
        '\t<variable name="FGS_FocusTint"><value condition="%s">fg_mark</value><value>ffffffff</value></variable>\n'
        '\t<variable name="FGS_PrimaryTint"><value condition="%s">24e8b04b</value><value>24ffffff</value></variable>\n'
        '\t<variable name="FGS_MarkTint"><value condition="%s">fg_mark</value><value>ffffffff</value></variable>\n' % (ON, ON, ON))


def esc_po(x):
    return x.replace('\\', '\\\\').replace('"', '\\"')


def strings():
    for d in sorted(os.listdir(LANG)):
        code = d.replace('resource.language.', '')
        p = os.path.join(LANG, d, 'strings.po')
        s = io.open(p, encoding='utf-8').read()
        if '"#32833"' in s:
            continue
        en, tr = STR['en_gb'], STR.get(code, STR['en_gb'])
        add = ''.join('\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (sid, esc_po(e), '' if code == 'en_gb' else esc_po(t))
                      for sid, e, t in ((32833, en[0], tr[0]), (32834, en[1], tr[1])))
        io.open(p, 'w', encoding='utf-8', newline='').write(s.rstrip('\n') + '\n' + add)


def row():
    t = io.open(P, encoding='utf-8').read()
    if 'id="%d"' % RID not in t:
        item = sr.clone(t, TEMPLATE, RID, [('$LOCALIZE[31880]', '$ADDON[skin.aeon.fuse 32833]'), ('aeon/icons/lock.png', 'aeon/icons/sparkle.png'),
                                           ('<onback>9567</onback>', '<onback>9600</onback>'), ('SetFocus(9567)', 'SetFocus(9600)'),
                                           ('row %d -->' % RID, 'row %d (0.56.59 focusgold) -->' % RID)])
        item = item.replace('aeon.kiosk', 'aeon.focusgold')
        t = sr.insert_after(t, AFTER, item)
        t = sr.set_item_visible(t, RID, '$EXP[FGS]')
        t = sr.renav(t, 9770)
        io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
    s = io.open(SET, encoding='utf-8').read()
    s = sr.add_help(s, RID, 32834)
    io.open(SET, 'w', encoding='utf-8', newline='\n').write(s)


def tints():
    n = 0
    pats = [(r'colordiffuse="ffffffff">fg/fgs_bar_dk\.png<', 'colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_dk.png<'),
            (r'colordiffuse="ffffffff">fg/fgs_bar\.png<', 'colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar.png<'),
            (r'(<texture(?:focus)? border="20")>fg/fgs_bar\.png<', r'\1 colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar.png<'),
            (r'(<texture(?:focus)? border="20")>fg/fgs_bar_dk\.png<', r'\1 colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_dk.png<'),
            (r'colordiffuse="24e8b04b"', 'colordiffuse="$VAR[FGS_PrimaryTint]"'),
            # the main button's 5-6 px edge stripe while it is not focused
            (r'(<width>[56]</width><height>\d+</height><texture colordiffuse=")fg_mark(">common/white\.png</texture><visible>!Control\.HasFocus\(\d+\)</visible>)',
             r'\1$VAR[FGS_MarkTint]\2')]
    for p in glob.glob(os.path.join(D, '*.xml')):
        s = io.open(p, encoding='utf-8').read()
        t = s
        for a, b in pats:
            t, k = re.subn(a, b, t)
            n += k
        if t != s:
            io.open(p, 'w', encoding='utf-8', newline='').write(t)
    # the Skin settings rows' focus ($VAR[FGS_Aeon_MenuFocusTex] tinted by Aeon_MenuFocusColR)
    p = os.path.join(D, 'Includes_Aeon_Glass.xml')
    s = io.open(p, encoding='utf-8').read()
    v = '<variable name="Aeon_MenuFocusColR">'
    if 'focusgold' not in s[s.index(v):s.index(v) + 400]:
        s = s.replace(v, v + '\n\t\t<value condition="$EXP[FGS] + %s">fg_mark</value><!-- 0.56.59 focusgold -->' % ON, 1)
    if 'name="FGS_FocusTint"' not in s:
        i = s.index('\t' + v)
        s = s[:i] + VARS + s[i:]
    if 'name="FGS_MarkTint"' not in s:
        i = s.index('\t' + v)
        s = s[:i] + '\t<variable name="FGS_MarkTint"><value condition="%s">fg_mark</value><value>ffffffff</value></variable>\n' % ON + s[i:]
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
    return n


if __name__ == '__main__':
    strings()
    row()
    print('tints changed:', tints())
