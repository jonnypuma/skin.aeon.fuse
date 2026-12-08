# -*- coding: utf-8 -*-
"""0.57.6 strings 32894-32919, all 23 languages: the person page (Custom_1180_Person.xml, person_0576.py; helper
person.py / plugin.py read them with xbmcaddon.Addon('skin.aeon.fuse')). The page also uses Kodi's own strings
342 Movies and 20343 TV shows. Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = list(range(32894, 32920))
EN = ['Person', 'Born', 'Place', 'Died', 'Known for', 'aged %s',
      '%s films', '%s TV shows', '%s in your library', '%s watched', '%s in progress',
      'Biography', 'Pictures', 'More', 'In your library', 'Not in your library', 'as %s', 'Other work', 'All',
      'Looking up %s…',
      'TMDb Helper is not installed. The person page needs it for the facts and the credits.',
      'Nothing found on TMDb for %s.',
      'Acting', 'Directing', 'Writing', 'Production']
T = {
    'cs_cz': ['Osobnost', 'Narození', 'Místo', 'Úmrtí', 'Známé tituly', 'věk %s',
              '%s filmů', '%s seriálů', '%s v knihovně', '%s zhlédnuto', '%s rozkoukáno',
              'Životopis', 'Obrázky', 'Více', 'V knihovně', 'Mimo knihovnu', 'jako %s', 'Další tvorba', 'Vše',
              'Vyhledávání: %s…',
              'TMDb Helper není nainstalovaný. Stránka osoby ho potřebuje pro údaje a filmografii.',
              'Na TMDb nebylo nic nalezeno pro %s.',
              'Herectví', 'Režie', 'Scénář', 'Produkce'],
    'da_dk': ['Person', 'Født', 'Sted', 'Død', 'Kendt for', '%s år',
              '%s film', '%s tv-serier', '%s i dit bibliotek', '%s set', '%s i gang',
              'Biografi', 'Billeder', 'Mere', 'I dit bibliotek', 'Ikke i dit bibliotek', 'som %s', 'Andet arbejde', 'Alle',
              'Slår %s op…',
              'TMDb Helper er ikke installeret. Personsiden bruger den til fakta og medvirken.',
              'Intet fundet på TMDb for %s.',
              'Skuespil', 'Instruktion', 'Manuskript', 'Produktion'],
    'de_de': ['Person', 'Geboren', 'Ort', 'Gestorben', 'Bekannt für', '%s Jahre',
              '%s Filme', '%s Serien', '%s in deiner Bibliothek', '%s gesehen', '%s angefangen',
              'Biografie', 'Bilder', 'Mehr', 'In deiner Bibliothek', 'Nicht in deiner Bibliothek', 'als %s', 'Weitere Werke', 'Alle',
              'Suche %s …',
              'TMDb Helper ist nicht installiert. Die Personenseite braucht es für Daten und Filmografie.',
              'Nichts auf TMDb gefunden für %s.',
              'Schauspiel', 'Regie', 'Drehbuch', 'Produktion'],
    'el_gr': ['Πρόσωπο', 'Γέννηση', 'Τόπος', 'Θάνατος', 'Γνωστά έργα', 'ηλικία %s',
              '%s ταινίες', '%s σειρές', '%s στη βιβλιοθήκη σας', '%s προβλήθηκαν', '%s σε εξέλιξη',
              'Βιογραφία', 'Εικόνες', 'Περισσότερα', 'Στη βιβλιοθήκη σας', 'Εκτός βιβλιοθήκης', 'ως %s', 'Άλλα έργα', 'Όλα',
              'Αναζήτηση %s…',
              'Το TMDb Helper δεν είναι εγκατεστημένο. Η σελίδα προσώπου το χρειάζεται για τα στοιχεία και τη φιλμογραφία.',
              'Δεν βρέθηκε τίποτα στο TMDb για %s.',
              'Υποκριτική', 'Σκηνοθεσία', 'Σενάριο', 'Παραγωγή'],
    'es_es': ['Persona', 'Nacimiento', 'Lugar', 'Fallecimiento', 'Conocido por', '%s años',
              '%s películas', '%s series', '%s en tu biblioteca', '%s vistos', '%s empezados',
              'Biografía', 'Imágenes', 'Más', 'En tu biblioteca', 'Fuera de tu biblioteca', 'como %s', 'Otros trabajos', 'Todo',
              'Buscando %s…',
              'TMDb Helper no está instalado. La página de la persona lo necesita para los datos y la filmografía.',
              'No se encontró nada en TMDb para %s.',
              'Interpretación', 'Dirección', 'Guion', 'Producción'],
    'fi_fi': ['Henkilö', 'Syntynyt', 'Paikka', 'Kuollut', 'Tunnetuimmat', '%s-vuotias',
              '%s elokuvaa', '%s TV-sarjaa', '%s kirjastossasi', '%s katsottu', '%s kesken',
              'Elämäkerta', 'Kuvat', 'Lisää', 'Kirjastossasi', 'Ei kirjastossasi', 'roolissa %s', 'Muut työt', 'Kaikki',
              'Haetaan: %s…',
              'TMDb Helper ei ole asennettu. Henkilösivu tarvitsee sitä tietoihin ja filmografiaan.',
              'TMDb:stä ei löytynyt mitään haulla %s.',
              'Näytteleminen', 'Ohjaus', 'Käsikirjoitus', 'Tuotanto'],
    'fr_fr': ['Personne', 'Naissance', 'Lieu', 'Décès', 'Connu pour', '%s ans',
              '%s films', '%s séries', '%s dans votre médiathèque', '%s vus', '%s en cours',
              'Biographie', 'Images', 'Plus', 'Dans votre médiathèque', 'Hors de votre médiathèque', 'rôle : %s',
              'Autres œuvres', 'Tout',
              'Recherche de %s…',
              "TMDb Helper n'est pas installé. La page de la personne en a besoin pour les informations et la filmographie.",
              'Rien trouvé sur TMDb pour %s.',
              'Interprétation', 'Réalisation', 'Scénario', 'Production'],
    'hu_hu': ['Személy', 'Született', 'Hely', 'Elhunyt', 'Ismert művei', '%s éves',
              '%s film', '%s sorozat', '%s a könyvtáradban', '%s megnézve', '%s folyamatban',
              'Életrajz', 'Képek', 'Több', 'A könyvtáradban', 'Nincs a könyvtáradban', 'szerep: %s', 'Egyéb munkák', 'Összes',
              '%s keresése…',
              'A TMDb Helper nincs telepítve. A személyoldalnak szüksége van rá az adatokhoz és a filmográfiához.',
              'Nincs találat a TMDb-n: %s.',
              'Színészet', 'Rendezés', 'Forgatókönyv', 'Produkció'],
    'it_it': ['Persona', 'Nascita', 'Luogo', 'Morte', 'Noto per', '%s anni',
              '%s film', '%s serie TV', '%s nella tua libreria', '%s visti', '%s in corso',
              'Biografia', 'Immagini', 'Altro', 'Nella tua libreria', 'Non nella tua libreria', 'nel ruolo di %s',
              'Altri lavori', 'Tutto',
              'Ricerca di %s…',
              'TMDb Helper non è installato. La pagina della persona ne ha bisogno per i dati e la filmografia.',
              'Nessun risultato su TMDb per %s.',
              'Recitazione', 'Regia', 'Sceneggiatura', 'Produzione'],
    'ja_jp': ['人物', '生年月日', '出身地', '没年月日', '代表作', '%s歳',
              '映画 %s 本', 'テレビ番組 %s 本', 'ライブラリに %s 本', '視聴済み %s', '視聴中 %s',
              '経歴', '画像', 'もっと見る', 'ライブラリ内', 'ライブラリにない作品', '%s 役', 'その他の作品', 'すべて',
              '%s を検索中…',
              'TMDb Helper がインストールされていません。人物ページの情報と出演作に必要です。',
              'TMDb で %s は見つかりませんでした。',
              '演技', '監督', '脚本', '製作'],
    'ko_kr': ['인물', '출생', '출생지', '사망', '대표작', '%s세',
              '영화 %s편', 'TV 프로그램 %s편', '라이브러리에 %s편', '%s편 시청함', '%s편 시청 중',
              '약력', '사진', '더 보기', '내 라이브러리', '라이브러리에 없음', '%s 역', '다른 작품', '전체',
              '%s 찾는 중…',
              'TMDb Helper가 설치되어 있지 않습니다. 인물 페이지의 정보와 출연작에 필요합니다.',
              'TMDb에서 %s을(를) 찾지 못했습니다.',
              '연기', '연출', '각본', '제작'],
    'nb_no': ['Person', 'Født', 'Sted', 'Død', 'Kjent for', '%s år',
              '%s filmer', '%s TV-serier', '%s i biblioteket ditt', '%s sett', '%s påbegynt',
              'Biografi', 'Bilder', 'Mer', 'I biblioteket ditt', 'Ikke i biblioteket ditt', 'som %s', 'Annet arbeid', 'Alle',
              'Slår opp %s …',
              'TMDb Helper er ikke installert. Personsiden trenger det for fakta og medvirkning.',
              'Fant ingenting på TMDb for %s.',
              'Skuespill', 'Regi', 'Manus', 'Produksjon'],
    'nl_nl': ['Persoon', 'Geboren', 'Plaats', 'Overleden', 'Bekend van', '%s jaar',
              '%s films', '%s series', '%s in je bibliotheek', '%s bekeken', '%s bezig',
              'Biografie', 'Afbeeldingen', 'Meer', 'In je bibliotheek', 'Niet in je bibliotheek', 'als %s', 'Ander werk', 'Alles',
              '%s opzoeken…',
              'TMDb Helper is niet geïnstalleerd. De persoonspagina heeft het nodig voor de gegevens en de filmografie.',
              'Niets gevonden op TMDb voor %s.',
              'Acteren', 'Regie', 'Scenario', 'Productie'],
    'pl_pl': ['Osoba', 'Data urodzenia', 'Miejsce', 'Data śmierci', 'Znane tytuły', 'wiek %s',
              'Filmy: %s', 'Seriale: %s', 'W bibliotece: %s', 'Obejrzane: %s', 'W trakcie: %s',
              'Biografia', 'Zdjęcia', 'Więcej', 'W twojej bibliotece', 'Poza twoją biblioteką', 'jako %s', 'Inne prace', 'Wszystko',
              'Wyszukiwanie: %s…',
              'TMDb Helper nie jest zainstalowany. Strona osoby potrzebuje go do danych i filmografii.',
              'Nic nie znaleziono w TMDb dla: %s.',
              'Aktorstwo', 'Reżyseria', 'Scenariusz', 'Produkcja'],
    'pt_br': ['Pessoa', 'Nascimento', 'Local', 'Falecimento', 'Conhecido por', '%s anos',
              '%s filmes', '%s séries', '%s na sua biblioteca', '%s assistidos', '%s em andamento',
              'Biografia', 'Imagens', 'Mais', 'Na sua biblioteca', 'Fora da sua biblioteca', 'como %s', 'Outros trabalhos', 'Tudo',
              'Buscando %s…',
              'O TMDb Helper não está instalado. A página da pessoa precisa dele para os dados e a filmografia.',
              'Nada encontrado no TMDb para %s.',
              'Atuação', 'Direção', 'Roteiro', 'Produção'],
    'pt_pt': ['Pessoa', 'Nascimento', 'Local', 'Morte', 'Conhecido por', '%s anos',
              '%s filmes', '%s séries', '%s na sua biblioteca', '%s vistos', '%s em curso',
              'Biografia', 'Imagens', 'Mais', 'Na sua biblioteca', 'Fora da sua biblioteca', 'como %s', 'Outros trabalhos', 'Tudo',
              'A procurar %s…',
              'O TMDb Helper não está instalado. A página da pessoa precisa dele para os dados e a filmografia.',
              'Nada encontrado no TMDb para %s.',
              'Representação', 'Realização', 'Argumento', 'Produção'],
    'ru_ru': ['Персона', 'Дата рождения', 'Место', 'Дата смерти', 'Известные работы', 'возраст %s',
              'Фильмов: %s', 'Сериалов: %s', 'В библиотеке: %s', 'Просмотрено: %s', 'Начато: %s',
              'Биография', 'Изображения', 'Ещё', 'В вашей библиотеке', 'Нет в вашей библиотеке', 'роль: %s', 'Другие работы', 'Все',
              'Поиск: %s…',
              'TMDb Helper не установлен. Он нужен странице персоны для сведений и фильмографии.',
              'На TMDb ничего не найдено: %s.',
              'Актёрская игра', 'Режиссура', 'Сценарий', 'Продюсирование'],
    'sv_se': ['Person', 'Född', 'Plats', 'Död', 'Känd för', '%s år',
              '%s filmer', '%s tv-serier', '%s i ditt bibliotek', '%s sedda', '%s påbörjade',
              'Biografi', 'Bilder', 'Mer', 'I ditt bibliotek', 'Inte i ditt bibliotek', 'som %s', 'Annat arbete', 'Alla',
              'Söker %s …',
              'TMDb Helper är inte installerat. Personsidan behöver det för fakta och medverkan.',
              'Inget hittades på TMDb för %s.',
              'Skådespeleri', 'Regi', 'Manus', 'Produktion'],
    'tr_tr': ['Kişi', 'Doğum', 'Yer', 'Ölüm', 'Bilinen yapımları', '%s yaşında',
              '%s film', '%s dizi', 'Kitaplığınızda %s', '%s izlendi', '%s devam ediyor',
              'Biyografi', 'Resimler', 'Daha fazla', 'Kitaplığınızda', 'Kitaplığınızda olmayanlar', '%s rolünde', 'Diğer işleri', 'Tümü',
              '%s aranıyor…',
              'TMDb Helper yüklü değil. Kişi sayfası bilgiler ve filmografi için ona ihtiyaç duyar.',
              "TMDb'de %s için bir şey bulunamadı.",
              'Oyunculuk', 'Yönetmenlik', 'Senaryo', 'Yapım'],
    'uk_ua': ['Персона', 'Дата народження', 'Місце', 'Дата смерті', 'Відомі роботи', 'вік %s',
              'Фільмів: %s', 'Серіалів: %s', 'У бібліотеці: %s', 'Переглянуто: %s', 'Розпочато: %s',
              'Біографія', 'Зображення', 'Більше', 'У вашій бібліотеці', 'Немає у вашій бібліотеці', 'роль: %s', 'Інші роботи', 'Усе',
              'Пошук: %s…',
              'TMDb Helper не встановлено. Він потрібен сторінці персони для відомостей і фільмографії.',
              'На TMDb нічого не знайдено: %s.',
              'Акторська гра', 'Режисура', 'Сценарій', 'Продюсування'],
    'zh_cn': ['人物', '出生', '出生地', '去世', '代表作', '%s 岁',
              '%s 部电影', '%s 部剧集', '媒体库中 %s 部', '已看 %s 部', '在看 %s 部',
              '简介', '图片', '更多', '在媒体库中', '不在媒体库中', '饰 %s', '其他作品', '全部',
              '正在查找 %s…',
              '未安装 TMDb Helper。人物页面需要它来获取资料和作品。',
              '在 TMDb 上未找到 %s。',
              '表演', '导演', '编剧', '制作'],
    'zh_tw': ['人物', '出生', '出生地', '逝世', '代表作', '%s 歲',
              '%s 部電影', '%s 部影集', '媒體櫃中 %s 部', '已看 %s 部', '觀看中 %s 部',
              '簡介', '圖片', '更多', '在媒體櫃中', '不在媒體櫃中', '飾 %s', '其他作品', '全部',
              '正在查詢 %s…',
              '未安裝 TMDb Helper。人物頁面需要它來取得資料與作品。',
              '在 TMDb 上找不到 %s。',
              '表演', '導演', '編劇', '製作'],
}


def esc(s):
    return s.replace(chr(92), chr(92) * 2).replace('"', chr(92) + '"')


def main():
    for code, row in T.items():
        assert len(row) == len(IDS), (code, len(row))
        for en, tr in zip(EN, row):
            assert en.count('%s') == tr.count('%s'), (code, en, tr)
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
