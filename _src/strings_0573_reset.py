# -*- coding: utf-8 -*-
"""0.57.3 strings 32870-32875, all 23 languages: Skin settings > changed-setting dots and Reset this category
(changedmarks_0573.py, helper resetcat.py). Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32870, 32871, 32872, 32873, 32874, 32875]
EN = ['Reset this category', 'All at default', 'Has changes',
      'A dot by a setting\'s icon means it differs from the skin\'s default. This puts every dotted setting on this page back to its default. Theme, skin style, colours and fonts stay as they are.',
      'Every setting here is at its default.',
      'Put these settings back to their defaults?']
T = {
    'cs_cz': ['Obnovit tuto kategorii', 'Vše výchozí', 'Má změny',
              'Tečka u ikony nastavení znamená, že se liší od výchozí hodnoty vzhledu. Toto vrátí všechna nastavení s tečkou na této stránce na výchozí. Motiv, styl vzhledu, barvy a písma zůstanou beze změny.',
              'Všechna nastavení zde jsou výchozí.', 'Vrátit tato nastavení na výchozí?'],
    'da_dk': ['Nulstil denne kategori', 'Alt som standard', 'Har ændringer',
              'En prik ved en indstillings ikon betyder, at den afviger fra skinnets standard. Dette sætter alle indstillinger med prik på denne side tilbage til standard. Tema, skinstil, farver og skrifttyper forbliver som de er.',
              'Alle indstillinger her er som standard.', 'Sæt disse indstillinger tilbage til standard?'],
    'de_de': ['Diese Kategorie zurücksetzen', 'Alles Standard', 'Hat Änderungen',
              'Ein Punkt am Symbol einer Einstellung bedeutet, dass sie vom Standard des Skins abweicht. Dies setzt alle markierten Einstellungen dieser Seite auf den Standard zurück. Thema, Skin-Stil, Farben und Schriften bleiben, wie sie sind.',
              'Alle Einstellungen hier sind auf Standard.', 'Diese Einstellungen auf den Standard zurücksetzen?'],
    'el_gr': ['Επαναφορά αυτής της κατηγορίας', 'Όλα στις προεπιλογές', 'Έχει αλλαγές',
              'Μια τελεία στο εικονίδιο μιας ρύθμισης σημαίνει ότι διαφέρει από την προεπιλογή του skin. Αυτό επαναφέρει όλες τις ρυθμίσεις με τελεία αυτής της σελίδας στις προεπιλογές. Το θέμα, το στυλ του skin, τα χρώματα και οι γραμματοσειρές μένουν ως έχουν.',
              'Όλες οι ρυθμίσεις εδώ είναι στις προεπιλογές.', 'Επαναφορά αυτών των ρυθμίσεων στις προεπιλογές;'],
    'es_es': ['Restablecer esta categoría', 'Todo predeterminado', 'Tiene cambios',
              'Un punto junto al icono de un ajuste indica que difiere del valor predeterminado de la skin. Esto devuelve a su valor predeterminado todos los ajustes con punto de esta página. El tema, el estilo de la skin, los colores y las fuentes no cambian.',
              'Todos los ajustes de aquí están en su valor predeterminado.', '¿Devolver estos ajustes a sus valores predeterminados?'],
    'fi_fi': ['Palauta tämä luokka', 'Kaikki oletuksina', 'Sisältää muutoksia',
              'Piste asetuksen kuvakkeen vieressä tarkoittaa, että se poikkeaa ulkoasun oletuksesta. Tämä palauttaa kaikki tämän sivun pisteellä merkityt asetukset oletuksiin. Teema, ulkoasun tyyli, värit ja fontit pysyvät ennallaan.',
              'Kaikki asetukset täällä ovat oletuksia.', 'Palautetaanko nämä asetukset oletuksiin?'],
    'fr_fr': ['Réinitialiser cette catégorie', 'Tout par défaut', 'A des changements',
              'Un point près de l\'icône d\'un réglage signifie qu\'il diffère de la valeur par défaut du skin. Ceci remet tous les réglages marqués d\'un point de cette page à leur valeur par défaut. Le thème, le style du skin, les couleurs et les polices ne changent pas.',
              'Tous les réglages ici sont par défaut.', 'Remettre ces réglages à leur valeur par défaut ?'],
    'hu_hu': ['Kategória visszaállítása', 'Minden alapértelmezett', 'Van változás',
              'A beállítás ikonja melletti pont azt jelzi, hogy eltér a felszín alapértelmezésétől. Ez az oldal összes ponttal jelölt beállítását visszaállítja alapértelmezettre. A téma, a felszín stílusa, a színek és a betűtípusok változatlanok maradnak.',
              'Itt minden beállítás alapértelmezett.', 'Visszaállítja ezeket a beállításokat alapértelmezettre?'],
    'it_it': ['Ripristina questa categoria', 'Tutto predefinito', 'Ha modifiche',
              'Un punto accanto all\'icona di un\'impostazione indica che è diversa dal valore predefinito della skin. Questo riporta al valore predefinito tutte le impostazioni con il punto di questa pagina. Tema, stile della skin, colori e caratteri restano come sono.',
              'Tutte le impostazioni qui sono predefinite.', 'Riportare queste impostazioni ai valori predefiniti?'],
    'ja_jp': ['このカテゴリーをリセット', 'すべて既定値', '変更あり',
              '設定のアイコンの横の点は、スキンの既定値と異なることを示します。このページで点の付いた設定をすべて既定値に戻します。テーマ、スキンのスタイル、配色、フォントはそのままです。',
              'ここの設定はすべて既定値です。', 'これらの設定を既定値に戻しますか？'],
    'ko_kr': ['이 카테고리 초기화', '모두 기본값', '변경 있음',
              '설정 아이콘 옆의 점은 스킨 기본값과 다르다는 뜻입니다. 이 페이지에서 점이 있는 모든 설정을 기본값으로 되돌립니다. 테마, 스킨 스타일, 색상, 글꼴은 그대로 유지됩니다.',
              '여기의 모든 설정이 기본값입니다.', '이 설정들을 기본값으로 되돌릴까요?'],
    'nb_no': ['Tilbakestill denne kategorien', 'Alt som standard', 'Har endringer',
              'En prikk ved ikonet til en innstilling betyr at den avviker fra skallets standard. Dette setter alle innstillinger med prikk på denne siden tilbake til standard. Tema, skallstil, farger og skrifttyper forblir som de er.',
              'Alle innstillinger her er som standard.', 'Sette disse innstillingene tilbake til standard?'],
    'nl_nl': ['Deze categorie herstellen', 'Alles standaard', 'Heeft wijzigingen',
              'Een stip bij het pictogram van een instelling betekent dat die afwijkt van de standaard van de skin. Dit zet elke instelling met een stip op deze pagina terug naar de standaard. Thema, skinstijl, kleuren en lettertypen blijven zoals ze zijn.',
              'Alle instellingen hier staan op de standaard.', 'Deze instellingen terugzetten naar de standaard?'],
    'pl_pl': ['Przywróć tę kategorię', 'Wszystko domyślne', 'Są zmiany',
              'Kropka przy ikonie ustawienia oznacza, że różni się ono od domyślnego ustawienia skórki. To przywraca wszystkie ustawienia z kropką na tej stronie do domyślnych. Motyw, styl skórki, kolory i czcionki pozostają bez zmian.',
              'Wszystkie ustawienia tutaj są domyślne.', 'Przywrócić te ustawienia do domyślnych?'],
    'pt_br': ['Redefinir esta categoria', 'Tudo no padrão', 'Tem alterações',
              'Um ponto junto ao ícone de uma configuração indica que ela difere do padrão da skin. Isso volta ao padrão todas as configurações com ponto desta página. Tema, estilo da skin, cores e fontes continuam como estão.',
              'Todas as configurações aqui estão no padrão.', 'Voltar estas configurações ao padrão?'],
    'pt_pt': ['Repor esta categoria', 'Tudo predefinido', 'Tem alterações',
              'Um ponto junto ao ícone de uma definição indica que difere da predefinição do skin. Isto repõe a predefinição de todas as definições com ponto desta página. O tema, o estilo do skin, as cores e os tipos de letra ficam como estão.',
              'Todas as definições aqui estão predefinidas.', 'Repor a predefinição destas definições?'],
    'ru_ru': ['Сбросить эту категорию', 'Всё по умолчанию', 'Есть изменения',
              'Точка у значка настройки означает, что она отличается от значения скина по умолчанию. Это вернёт все отмеченные точкой настройки на этой странице к значениям по умолчанию. Тема, стиль скина, цвета и шрифты не меняются.',
              'Все настройки здесь по умолчанию.', 'Вернуть эти настройки к значениям по умолчанию?'],
    'sv_se': ['Återställ den här kategorin', 'Allt som standard', 'Har ändringar',
              'En prick vid en inställnings ikon betyder att den skiljer sig från skalets standard. Detta återställer alla inställningar med prick på den här sidan till standard. Tema, skalstil, färger och typsnitt förblir som de är.',
              'Alla inställningar här är som standard.', 'Återställa de här inställningarna till standard?'],
    'tr_tr': ['Bu kategoriyi sıfırla', 'Tümü varsayılan', 'Değişiklik var',
              'Bir ayarın simgesinin yanındaki nokta, ayarın kaplamanın varsayılanından farklı olduğunu gösterir. Bu, bu sayfadaki noktalı tüm ayarları varsayılana döndürür. Tema, kaplama stili, renkler ve yazı tipleri olduğu gibi kalır.',
              'Buradaki tüm ayarlar varsayılan.', 'Bu ayarlar varsayılana döndürülsün mü?'],
    'uk_ua': ['Скинути цю категорію', 'Усе за замовчуванням', 'Є зміни',
              'Крапка біля значка налаштування означає, що воно відрізняється від значення скіна за замовчуванням. Це поверне всі позначені крапкою налаштування на цій сторінці до значень за замовчуванням. Тема, стиль скіна, кольори й шрифти не зміняться.',
              'Усі налаштування тут за замовчуванням.', 'Повернути ці налаштування до значень за замовчуванням?'],
    'zh_cn': ['重置此类别', '全部为默认值', '有更改',
              '设置图标旁的圆点表示它与皮肤默认值不同。此操作会把本页所有带圆点的设置恢复为默认值。主题、皮肤样式、配色和字体保持不变。',
              '这里的所有设置都是默认值。', '将这些设置恢复为默认值？'],
    'zh_tw': ['重設此類別', '全部為預設值', '有變更',
              '設定圖示旁的圓點表示它與面板預設值不同。此操作會把本頁所有帶圓點的設定恢復為預設值。主題、面板樣式、配色和字型保持不變。',
              '這裡的所有設定都是預設值。', '將這些設定恢復為預設值？'],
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
    print('strings %d-%d in %d languages' % (IDS[0], IDS[-1], len(os.listdir(L))))


if __name__ == '__main__':
    main()
