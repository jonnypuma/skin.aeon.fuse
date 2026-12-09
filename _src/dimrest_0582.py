# -*- coding: utf-8 -*-
"""0.58.2 Skin settings > library views > Dim the other tiles (row 9893, Skin.HasSetting(aeon.dimrest), off by default;
user 2026-12-09: "Dim the rest <-- let this be a view setting to enable/disable"). The covers are written by
spotlight_0582.py (Fused Glass artwork views). Shown in the Fused Glass themes only (the only views that have it).
Strings 32923 (row) / 32924 (help) in all languages. Run after spotlight_0582.py, then changedmarks_0573.py and
ok_only.py. Repeatable."""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import settings_rows as sr  # noqa: E402

D = os.path.join(HERE, '..', '1080i')
LANG = os.path.join(HERE, '..', 'language')
P = os.path.join(D, 'SkinSettings.xml')
SET = os.path.join(D, 'Includes_Settings.xml')
RID, AFTER, TEMPLATE = 9893, 9714, 9761
STR = {
    'en_gb': ('Dim the other tiles', 'Artwork views (walls, Flix, cards): every tile except the focused one dims, like a spotlight.'),
    'cs_cz': ('Ztlumit ostatní dlaždice', 'Pohledy s obrázky (stěny, Flix, karty): všechny dlaždice kromě vybrané se ztlumí jako pod reflektorem.'),
    'da_dk': ('Dæmp de andre felter', 'Billedvisninger (vægge, Flix, kort): alle felter undtagen det valgte dæmpes som i et spotlys.'),
    'de_de': ('Andere Kacheln abdunkeln', 'Bildansichten (Wände, Flix, Karten): alle Kacheln außer der gewählten werden abgedunkelt, wie im Scheinwerferlicht.'),
    'el_gr': ('Σκίαση των άλλων πλακιδίων', 'Προβολές εικόνων (τοίχοι, Flix, κάρτες): όλα τα πλακίδια εκτός του επιλεγμένου σκιάζονται, σαν προβολέας.'),
    'es_es': ('Atenuar los demás mosaicos', 'Vistas de imágenes (muros, Flix, tarjetas): todos los mosaicos menos el seleccionado se atenúan, como un foco.'),
    'fi_fi': ('Himmennä muut ruudut', 'Kuvanäkymät (seinät, Flix, kortit): kaikki ruudut paitsi valittu himmenevät kuin valokeilassa.'),
    'fr_fr': ('Assombrir les autres vignettes', 'Vues d\'images (murs, Flix, cartes) : toutes les vignettes sauf celle choisie s\'assombrissent, comme sous un projecteur.'),
    'hu_hu': ('A többi csempe elhalványítása', 'Képes nézetek (falak, Flix, kártyák): a kijelölt kivételével minden csempe elsötétül, mint egy reflektorfényben.'),
    'it_it': ('Attenua gli altri riquadri', 'Viste con immagini (pareti, Flix, schede): tutti i riquadri tranne quello selezionato si attenuano, come sotto un riflettore.'),
    'ja_jp': ('他のタイルを暗くする', 'アートワーク表示 (ウォール、Flix、カード): 選択中以外のタイルを暗くし、スポットライトのように見せます。'),
    'ko_kr': ('다른 타일 어둡게', '아트워크 보기(월, Flix, 카드): 선택한 타일을 제외한 모든 타일을 스포트라이트처럼 어둡게 합니다.'),
    'nb_no': ('Demp de andre flisene', 'Bildevisninger (vegger, Flix, kort): alle fliser unntatt den valgte dempes, som i et spotlys.'),
    'nl_nl': ('Andere tegels dimmen', 'Afbeeldingsweergaven (wanden, Flix, kaarten): alle tegels behalve de gekozen worden gedimd, als in een spotlight.'),
    'pl_pl': ('Przyciemnij pozostałe kafelki', 'Widoki z grafiką (ściany, Flix, karty): wszystkie kafelki poza zaznaczonym są przyciemnione jak w świetle reflektora.'),
    'pt_br': ('Escurecer os outros blocos', 'Vistas de imagens (paredes, Flix, cartões): todos os blocos exceto o selecionado escurecem, como sob um holofote.'),
    'pt_pt': ('Escurecer os outros blocos', 'Vistas de imagens (paredes, Flix, cartões): todos os blocos exceto o selecionado escurecem, como sob um holofote.'),
    'ru_ru': ('Затемнять остальные плитки', 'Виды с обложками (стены, Flix, карточки): все плитки, кроме выбранной, затемняются, как под прожектором.'),
    'sv_se': ('Dämpa de andra rutorna', 'Bildvyer (väggar, Flix, kort): alla rutor utom den valda dämpas, som i en strålkastare.'),
    'tr_tr': ('Diğer kutucukları karart', 'Görsel görünümler (duvarlar, Flix, kartlar): seçili olan dışındaki tüm kutucuklar spot ışığı gibi kararır.'),
    'uk_ua': ('Затемнювати інші плитки', 'Види з обкладинками (стіни, Flix, картки): усі плитки, крім вибраної, затемнюються, як під прожектором.'),
    'zh_cn': ('调暗其他图块', '图片视图（墙、Flix、卡片）：除选中项外的所有图块都会变暗，像聚光灯一样。'),
    'zh_tw': ('調暗其他圖塊', '圖片檢視（牆、Flix、卡片）：除選取項目外的所有圖塊都會變暗，像聚光燈一樣。')}


def esc_po(x):
    return x.replace('\\', '\\\\').replace('"', '\\"')


def strings():
    for d in sorted(os.listdir(LANG)):
        code = d.replace('resource.language.', '')
        p = os.path.join(LANG, d, 'strings.po')
        s = io.open(p, encoding='utf-8').read()
        if '"#32923"' in s:
            continue
        en, tr = STR['en_gb'], STR.get(code, STR['en_gb'])
        add = ''.join('\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (sid, esc_po(e), '' if code == 'en_gb' else esc_po(t))
                      for sid, e, t in ((32923, en[0], tr[0]), (32924, en[1], tr[1])))
        io.open(p, 'w', encoding='utf-8', newline='').write(s.rstrip('\n') + '\n' + add)


def row():
    t = io.open(P, encoding='utf-8').read()
    if 'id="%d"' % RID not in t:
        item = sr.clone(t, TEMPLATE, RID, [('$ADDON[skin.aeon.fuse 32485]', '$ADDON[skin.aeon.fuse 32923]'),
                                           ('aeon/icons/info.png', 'aeon/icons/sparkle.png'),
                                           ('row %d -->' % RID, 'row %d (0.58.2 dimrest) -->' % RID)])
        item = item.replace('aeon.osd.castphotos', 'aeon.dimrest')
        t = sr.insert_after(t, AFTER, item)
        t = sr.set_item_visible(t, RID, '$EXP[Aeon_FGlass]')
        t = sr.renav(t, 9774)
        io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
    s = io.open(SET, encoding='utf-8').read()
    s = sr.add_help(s, RID, 32924)
    io.open(SET, 'w', encoding='utf-8', newline='\n').write(s)


if __name__ == '__main__':
    strings()
    row()
    print('row', RID, 'ok')
