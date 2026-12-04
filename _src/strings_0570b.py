# -*- coding: utf-8 -*-
"""0.57.0: string 31250 (the playlist editor's empty hint) said "press OK"; Kodi 22's editor adds with Add in the
context menu (or the Queue key), not on OK. New text in all 23 languages. Run from the skin folder. Repeatable."""
import io
import os
import re

ID = 31250
EN = 'Empty. Pick songs or albums, then choose Add in the context menu.'
T = {
    'cs_cz': 'Prázdné. Vyberte skladby či alba a v místní nabídce zvolte Přidat.',
    'da_dk': 'Tom. Vælg sange eller album, og vælg Tilføj i genvejsmenuen.',
    'de_de': 'Leer. Titel oder Alben wählen, dann im Kontextmenü Hinzufügen.',
    'el_gr': 'Κενή. Διαλέξτε τραγούδια ή άλμπουμ και Προσθήκη από το μενού.',
    'es_es': 'Vacía. Elige canciones o álbumes y usa Añadir en el menú contextual.',
    'fi_fi': 'Tyhjä. Valitse kappaleita tai albumeita ja valikosta Lisää.',
    'fr_fr': 'Vide. Choisissez des morceaux ou albums, puis Ajouter dans le menu.',
    'hu_hu': 'Üres. Válassz dalokat vagy albumokat, majd a menüben Hozzáadás.',
    'it_it': 'Vuota. Scegli brani o album, poi Aggiungi nel menu contestuale.',
    'ja_jp': '空です。曲かアルバムを選び、コンテキストメニューの「追加」を選びます。',
    'ko_kr': '비어 있습니다. 노래나 앨범을 고르고 메뉴에서 추가를 선택하세요.',
    'nb_no': 'Tom. Velg sanger eller album, og velg Legg til i hurtigmenyen.',
    'nl_nl': 'Leeg. Kies nummers of albums en kies Toevoegen in het contextmenu.',
    'pl_pl': 'Pusta. Wybierz utwory lub albumy i w menu kontekstowym Dodaj.',
    'pt_br': 'Vazia. Escolha músicas ou álbuns e use Adicionar no menu de contexto.',
    'pt_pt': 'Vazia. Escolha músicas ou álbuns e use Adicionar no menu de contexto.',
    'ru_ru': 'Пусто. Выберите песни или альбомы и пункт «Добавить» в меню.',
    'sv_se': 'Tom. Välj låtar eller album och välj Lägg till i snabbmenyn.',
    'tr_tr': 'Boş. Şarkı veya albüm seçin, sonra bağlam menüsünde Ekle.',
    'uk_ua': 'Порожньо. Виберіть пісні чи альбоми й пункт «Додати» в меню.',
    'zh_cn': '空。选择歌曲或专辑，然后在上下文菜单中选择“添加”。',
    'zh_tw': '空的。選擇歌曲或專輯，然後在操作選單中選擇「新增」。',
}


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def main():
    base = 'language'
    for d in sorted(os.listdir(base)):
        lang = d.replace('resource.language.', '')
        p = os.path.join(base, d, 'strings.po')
        s = io.open(p, encoding='utf-8').read()
        pat = re.compile(r'(msgctxt "#%d"\nmsgid ")[^\n]*("\nmsgstr ")[^\n]*(")' % ID)
        assert len(pat.findall(s)) == 1, p
        val = '' if lang == 'en_gb' else esc(T[lang])
        s = pat.sub(lambda m: m.group(1) + esc(EN) + m.group(2) + val + m.group(3), s)
        io.open(p, 'w', encoding='utf-8', newline='').write(s)
    print('ok', len(os.listdir(base)))


if __name__ == '__main__':
    main()
