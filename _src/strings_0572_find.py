# -*- coding: utf-8 -*-
"""0.57.2 strings 32867-32869, all 23 languages: Skin settings > Find a setting (findsetting_0572.py, helper
findsetting.py). Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32867, 32868, 32869]
EN = ['Find a setting', 'No setting matches', 'Find a setting: type part of its name. OK on a result opens its category with the setting in focus.']
T = {
    'cs_cz': ['Najít nastavení', 'Žádné nastavení neodpovídá', 'Najít nastavení: napište část jeho názvu. OK na výsledku otevře jeho kategorii s nastavením ve fokusu.'],
    'da_dk': ['Find en indstilling', 'Ingen indstilling matcher', 'Find en indstilling: skriv en del af dens navn. OK på et resultat åbner dens kategori med indstillingen i fokus.'],
    'de_de': ['Einstellung suchen', 'Keine Einstellung passt', 'Einstellung suchen: einen Teil ihres Namens eingeben. OK auf einem Treffer öffnet ihre Kategorie mit der Einstellung im Fokus.'],
    'el_gr': ['Εύρεση ρύθμισης', 'Καμία ρύθμιση δεν ταιριάζει', 'Εύρεση ρύθμισης: πληκτρολογήστε μέρος του ονόματός της. Το OK σε ένα αποτέλεσμα ανοίγει την κατηγορία του με τη ρύθμιση επιλεγμένη.'],
    'es_es': ['Buscar un ajuste', 'Ningún ajuste coincide', 'Buscar un ajuste: escribe parte de su nombre. OK en un resultado abre su categoría con el ajuste seleccionado.'],
    'fi_fi': ['Etsi asetus', 'Mikään asetus ei vastaa', 'Etsi asetus: kirjoita osa sen nimestä. OK tuloksessa avaa sen luokan asetus valittuna.'],
    'fr_fr': ['Trouver un réglage', 'Aucun réglage ne correspond', 'Trouver un réglage : tapez une partie de son nom. OK sur un résultat ouvre sa catégorie avec le réglage sélectionné.'],
    'hu_hu': ['Beállítás keresése', 'Nincs egyező beállítás', 'Beállítás keresése: írja be a neve egy részét. Az OK egy találaton megnyitja a kategóriáját a beállításon állva.'],
    'it_it': ["Trova un'impostazione", 'Nessuna impostazione corrisponde', "Trova un'impostazione: scrivi parte del suo nome. OK su un risultato apre la sua categoria con l'impostazione selezionata."],
    'ja_jp': ['設定を検索', '一致する設定はありません', '設定を検索: 名前の一部を入力します。結果で OK を押すと、その設定にフォーカスした状態でカテゴリーが開きます。'],
    'ko_kr': ['설정 찾기', '일치하는 설정 없음', '설정 찾기: 이름의 일부를 입력하세요. 결과에서 OK를 누르면 해당 설정에 초점을 둔 채 카테고리가 열립니다.'],
    'nb_no': ['Finn en innstilling', 'Ingen innstilling passer', 'Finn en innstilling: skriv en del av navnet. OK på et treff åpner kategorien med innstillingen i fokus.'],
    'nl_nl': ['Instelling zoeken', 'Geen instelling gevonden', 'Instelling zoeken: typ een deel van de naam. OK op een resultaat opent de categorie met de instelling geselecteerd.'],
    'pl_pl': ['Znajdź ustawienie', 'Brak pasującego ustawienia', 'Znajdź ustawienie: wpisz część jego nazwy. OK na wyniku otwiera jego kategorię z zaznaczonym ustawieniem.'],
    'pt_br': ['Encontrar uma configuração', 'Nenhuma configuração corresponde', 'Encontrar uma configuração: digite parte do nome. OK em um resultado abre a categoria com a configuração em foco.'],
    'pt_pt': ['Encontrar uma definição', 'Nenhuma definição corresponde', 'Encontrar uma definição: escreva parte do nome. OK num resultado abre a categoria com a definição em foco.'],
    'ru_ru': ['Найти настройку', 'Подходящих настроек нет', 'Найти настройку: введите часть её названия. OK на результате открывает её категорию с этой настройкой в фокусе.'],
    'sv_se': ['Hitta en inställning', 'Ingen inställning matchar', 'Hitta en inställning: skriv en del av namnet. OK på en träff öppnar kategorin med inställningen i fokus.'],
    'tr_tr': ['Ayar bul', 'Eşleşen ayar yok', 'Ayar bul: adının bir kısmını yazın. Bir sonuçta OK, ayar seçili olarak kategorisini açar.'],
    'uk_ua': ['Знайти налаштування', 'Немає відповідних налаштувань', 'Знайти налаштування: введіть частину назви. OK на результаті відкриває його категорію з цим налаштуванням у фокусі.'],
    'zh_cn': ['查找设置', '没有匹配的设置', '查找设置：输入名称的一部分。在结果上按 OK 会打开其类别并选中该设置。'],
    'zh_tw': ['尋找設定', '沒有相符的設定', '尋找設定：輸入名稱的一部分。在結果上按 OK 會開啟其類別並選取該設定。'],
}


def esc(s):
    return s.replace(chr(92), chr(92) * 2).replace('"', chr(92) + '"')


def main():
    for code, row in T.items():
        assert len(row) == len(IDS), (code, len(row))
    for d in sorted(os.listdir(L)):
        p = os.path.join(L, d, 'strings.po')
        t = io.open(p, encoding='utf-8').read()
        code = d.replace('resource.language.', '')
        for i, sid in enumerate(IDS):
            tr = '' if code == 'en_gb' else esc(T[code][i])
            m = re.search(r'(msgctxt "#%d"\nmsgid ")(.*)("\nmsgstr ")(.*)(")' % sid, t)
            block = 'msgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"' % (sid, esc(EN[i]), tr)
            if m:
                t = t[:m.start()] + block + t[m.end():]
            else:
                t = t.rstrip('\n') + '\n\n' + block + '\n'
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print('strings 32867-32869 in %d languages' % len(os.listdir(L)))


if __name__ == '__main__':
    main()
