# -*- coding: utf-8 -*-
"""0.57.8 / helper 0.3.143 strings, all 23 languages: adding films to Radarr and shows to Sonarr.
Helper (script.aeon.helper) 32053-32069: dialogs, notes, the settings rows (arradd.py, resources/settings.xml).
Skin 32920 the Context menu page's fifth item, 32922 its state when neither app is set up, 32921 the page's note =
the language's own 32364 + one sentence about the new item (its "Planner sources" is the helper's 32030 in that
language). Repeatable."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.join(HERE, '..', 'language')
HELPER = os.path.join(HERE, '..', '..', 'script.aeon.helper', 'resources', 'language')

H_IDS = list(range(32053, 32070))
H_EN = ['Add movie', 'Add TV show', 'Already in %s', 'Added to %s, searching', 'Added to %s', 'Quality profile',
        'Root folder', 'Search when added', 'Could not add to %s', '%s free', 'Downloaded', 'Wanted', 'Not monitored',
        "Titles you add from a person page or with the Add movie / Add TV show context items get this profile. OK lists the app's profiles.",
        "Where titles you add are saved. OK lists the app's root folders and their free space.",
        'Start looking for a title as soon as it is added.',
        'The search starts at once.']
S_EN = {32920: 'Add movie / Add TV show', 32922: 'Needs Radarr or Sonarr'}
EXTRA_EN = 'Add movie shows in the film library and Add TV show in the TV show library once Radarr or Sonarr is set up ({ps}).'

T = {
    'cs_cz': (['Přidat film', 'Přidat seriál', 'Už je v %s', 'Přidáno do %s, hledá se', 'Přidáno do %s', 'Profil kvality',
               'Kořenová složka', 'Hledat po přidání', 'Nelze přidat do %s', '%s volno', 'Staženo', 'Hledané', 'Nesledováno',
               'Tituly přidané ze stránky osoby nebo položkami Přidat film / Přidat seriál v kontextové nabídce dostanou tento profil. OK zobrazí profily aplikace.',
               'Kam se přidané tituly ukládají. OK zobrazí kořenové složky aplikace a jejich volné místo.',
               'Začít hledat titul hned po přidání.', 'Hledání začne hned.'],
              'Přidat film / Přidat seriál', 'Vyžaduje Radarr nebo Sonarr',
              'Přidat film se zobrazí v knihovně filmů a Přidat seriál v knihovně seriálů, jakmile je nastaven Radarr nebo Sonarr ({ps}).'),
    'da_dk': (['Tilføj film', 'Tilføj tv-serie', 'Allerede i %s', 'Tilføjet til %s, søger', 'Tilføjet til %s', 'Kvalitetsprofil',
               'Rodmappe', 'Søg ved tilføjelse', 'Kunne ikke tilføje til %s', '%s ledig', 'Hentet', 'Ønsket', 'Ikke overvåget',
               'Titler, du tilføjer fra en personside eller med kontekstpunkterne Tilføj film / Tilføj tv-serie, får denne profil. OK viser appens profiler.',
               'Hvor titler, du tilføjer, gemmes. OK viser appens rodmapper og deres ledige plads.',
               'Begynd at søge efter en titel, så snart den er tilføjet.', 'Søgningen starter med det samme.'],
              'Tilføj film / Tilføj tv-serie', 'Kræver Radarr eller Sonarr',
              'Tilføj film vises i filmbiblioteket og Tilføj tv-serie i tv-seriebiblioteket, når Radarr eller Sonarr er sat op ({ps}).'),
    'de_de': (['Film hinzufügen', 'Serie hinzufügen', 'Schon in %s', 'Zu %s hinzugefügt, Suche läuft', 'Zu %s hinzugefügt',
               'Qualitätsprofil', 'Stammordner', 'Beim Hinzufügen suchen', 'Konnte nicht zu %s hinzufügen', '%s frei',
               'Heruntergeladen', 'Gesucht', 'Nicht überwacht',
               'Titel, die du über eine Personenseite oder die Kontextpunkte Film hinzufügen / Serie hinzufügen hinzufügst, bekommen dieses Profil. OK zeigt die Profile der App.',
               'Wo hinzugefügte Titel gespeichert werden. OK zeigt die Stammordner der App und ihren freien Platz.',
               'Gleich nach dem Hinzufügen nach dem Titel suchen.', 'Die Suche startet sofort.'],
              'Film hinzufügen / Serie hinzufügen', 'Braucht Radarr oder Sonarr',
              'Film hinzufügen erscheint in der Filmbibliothek und Serie hinzufügen in der Serienbibliothek, sobald Radarr oder Sonarr eingerichtet ist ({ps}).'),
    'el_gr': (['Προσθήκη ταινίας', 'Προσθήκη σειράς', 'Ήδη στο %s', 'Προστέθηκε στο %s, γίνεται αναζήτηση', 'Προστέθηκε στο %s',
               'Προφίλ ποιότητας', 'Ριζικός φάκελος', 'Αναζήτηση κατά την προσθήκη', 'Δεν ήταν δυνατή η προσθήκη στο %s',
               '%s ελεύθερα', 'Ληφθέν', 'Ζητούμενο', 'Χωρίς παρακολούθηση',
               'Οι τίτλοι που προσθέτετε από μια σελίδα προσώπου ή με τα στοιχεία Προσθήκη ταινίας / Προσθήκη σειράς του μενού επιλογών παίρνουν αυτό το προφίλ. Το OK δείχνει τα προφίλ της εφαρμογής.',
               'Πού αποθηκεύονται οι τίτλοι που προσθέτετε. Το OK δείχνει τους ριζικούς φακέλους της εφαρμογής και τον ελεύθερο χώρο τους.',
               'Έναρξη αναζήτησης ενός τίτλου μόλις προστεθεί.', 'Η αναζήτηση ξεκινά αμέσως.'],
              'Προσθήκη ταινίας / Προσθήκη σειράς', 'Χρειάζεται Radarr ή Sonarr',
              'Η Προσθήκη ταινίας εμφανίζεται στη βιβλιοθήκη ταινιών και η Προσθήκη σειράς στη βιβλιοθήκη σειρών μόλις ρυθμιστεί το Radarr ή το Sonarr ({ps}).'),
    'es_es': (['Añadir película', 'Añadir serie', 'Ya está en %s', 'Añadido a %s, buscando', 'Añadido a %s', 'Perfil de calidad',
               'Carpeta raíz', 'Buscar al añadir', 'No se pudo añadir a %s', '%s libres', 'Descargado', 'Buscado', 'Sin monitorizar',
               'Los títulos que añadas desde la página de una persona o con Añadir película / Añadir serie del menú contextual reciben este perfil. OK muestra los perfiles de la aplicación.',
               'Dónde se guardan los títulos que añadas. OK muestra las carpetas raíz de la aplicación y su espacio libre.',
               'Empezar a buscar un título en cuanto se añade.', 'La búsqueda empieza enseguida.'],
              'Añadir película / Añadir serie', 'Necesita Radarr o Sonarr',
              'Añadir película aparece en la biblioteca de películas y Añadir serie en la de series cuando Radarr o Sonarr está configurado ({ps}).'),
    'fi_fi': (['Lisää elokuva', 'Lisää TV-sarja', 'Jo palvelussa %s', 'Lisätty palveluun %s, haetaan', 'Lisätty palveluun %s',
               'Laatuprofiili', 'Juurikansio', 'Hae lisättäessä', 'Lisäys palveluun %s epäonnistui', '%s vapaana', 'Ladattu',
               'Haluttu', 'Ei seurannassa',
               'Henkilösivulta tai kontekstivalikon kohdilla Lisää elokuva / Lisää TV-sarja lisätyt nimikkeet saavat tämän profiilin. OK näyttää sovelluksen profiilit.',
               'Minne lisätyt nimikkeet tallennetaan. OK näyttää sovelluksen juurikansiot ja niiden vapaan tilan.',
               'Aloita nimikkeen haku heti, kun se on lisätty.', 'Haku alkaa heti.'],
              'Lisää elokuva / Lisää TV-sarja', 'Vaatii Radarrin tai Sonarrin',
              'Lisää elokuva näkyy elokuvakirjastossa ja Lisää TV-sarja TV-sarjakirjastossa, kun Radarr tai Sonarr on määritetty ({ps}).'),
    'fr_fr': (['Ajouter un film', 'Ajouter une série', 'Déjà dans %s', 'Ajouté à %s, recherche en cours', 'Ajouté à %s',
               'Profil de qualité', 'Dossier racine', 'Rechercher à l’ajout', 'Impossible d’ajouter à %s', '%s libres',
               'Téléchargé', 'Recherché', 'Non surveillé',
               'Les titres ajoutés depuis la page d’une personne ou avec Ajouter un film / Ajouter une série du menu contextuel reçoivent ce profil. OK affiche les profils de l’application.',
               'Où les titres ajoutés sont enregistrés. OK affiche les dossiers racine de l’application et leur espace libre.',
               'Lancer la recherche d’un titre dès qu’il est ajouté.', 'La recherche démarre tout de suite.'],
              'Ajouter un film / Ajouter une série', 'Nécessite Radarr ou Sonarr',
              'Ajouter un film apparaît dans la bibliothèque de films et Ajouter une série dans celle des séries dès que Radarr ou Sonarr est configuré ({ps}).'),
    'hu_hu': (['Film hozzáadása', 'Sorozat hozzáadása', 'Már benne van: %s', 'Hozzáadva: %s, keresés folyamatban', 'Hozzáadva: %s',
               'Minőségi profil', 'Gyökérmappa', 'Keresés hozzáadáskor', 'Nem sikerült hozzáadni: %s', '%s szabad', 'Letöltve',
               'Keresett', 'Nincs figyelve',
               'A személy oldaláról vagy a helyi menü Film hozzáadása / Sorozat hozzáadása pontjaival hozzáadott címek ezt a profilt kapják. Az OK megmutatja az alkalmazás profiljait.',
               'Ahová a hozzáadott címek kerülnek. Az OK megmutatja az alkalmazás gyökérmappáit és a szabad helyet.',
               'A cím keresése rögtön a hozzáadás után indul.', 'A keresés azonnal indul.'],
              'Film hozzáadása / Sorozat hozzáadása', 'Radarr vagy Sonarr kell',
              'A Film hozzáadása a filmkönyvtárban, a Sorozat hozzáadása a sorozatkönyvtárban jelenik meg, amint a Radarr vagy a Sonarr be van állítva ({ps}).'),
    'it_it': (['Aggiungi film', 'Aggiungi serie TV', 'Già in %s', 'Aggiunto a %s, ricerca avviata', 'Aggiunto a %s',
               'Profilo qualità', 'Cartella principale', 'Cerca all’aggiunta', 'Impossibile aggiungere a %s', '%s liberi',
               'Scaricato', 'Cercato', 'Non monitorato',
               'I titoli aggiunti dalla pagina di una persona o con Aggiungi film / Aggiungi serie TV del menu contestuale ricevono questo profilo. OK mostra i profili dell’app.',
               'Dove vengono salvati i titoli aggiunti. OK mostra le cartelle principali dell’app e il loro spazio libero.',
               'Avvia la ricerca di un titolo appena viene aggiunto.', 'La ricerca parte subito.'],
              'Aggiungi film / Aggiungi serie TV', 'Serve Radarr o Sonarr',
              'Aggiungi film compare nella libreria dei film e Aggiungi serie TV in quella delle serie TV quando Radarr o Sonarr è configurato ({ps}).'),
    'ja_jp': (['映画を追加', 'TV番組を追加', '%s に登録済み', '%s に追加しました（検索中）', '%s に追加しました', '品質プロファイル',
               'ルートフォルダー', '追加時に検索', '%s に追加できませんでした', '空き %s', 'ダウンロード済み', '未取得', '監視なし',
               '人物ページやコンテキストメニューの「映画を追加」「TV番組を追加」で追加したタイトルにこのプロファイルを使います。OKでアプリのプロファイル一覧を表示します。',
               '追加したタイトルの保存先です。OKでアプリのルートフォルダーと空き容量を表示します。',
               '追加したらすぐにタイトルの検索を始めます。', '検索はすぐに始まります。'],
              '映画を追加 / TV番組を追加', 'RadarrかSonarrが必要',
              'RadarrまたはSonarrを設定すると（{ps}）、映画ライブラリに「映画を追加」、TV番組ライブラリに「TV番組を追加」が表示されます。'),
    'ko_kr': (['영화 추가', 'TV 프로그램 추가', '이미 %s에 있음', '%s에 추가함, 검색 중', '%s에 추가함', '품질 프로필', '루트 폴더',
               '추가할 때 검색', '%s에 추가할 수 없음', '%s 여유', '다운로드됨', '찾는 중', '모니터링 안 함',
               '인물 페이지나 컨텍스트 메뉴의 영화 추가 / TV 프로그램 추가로 추가한 작품에 이 프로필을 씁니다. OK를 누르면 앱의 프로필 목록이 나옵니다.',
               '추가한 작품이 저장되는 곳입니다. OK를 누르면 앱의 루트 폴더와 여유 공간이 나옵니다.',
               '작품을 추가하자마자 검색을 시작합니다.', '검색이 바로 시작됩니다.'],
              '영화 추가 / TV 프로그램 추가', 'Radarr 또는 Sonarr 필요',
              'Radarr나 Sonarr를 설정하면({ps}) 영화 라이브러리에 영화 추가가, TV 프로그램 라이브러리에 TV 프로그램 추가가 나타납니다.'),
    'nb_no': (['Legg til film', 'Legg til TV-serie', 'Allerede i %s', 'Lagt til i %s, søker', 'Lagt til i %s', 'Kvalitetsprofil',
               'Rotmappe', 'Søk når den legges til', 'Kunne ikke legge til i %s', '%s ledig', 'Lastet ned', 'Ønsket', 'Ikke overvåket',
               'Titler du legger til fra en personside eller med kontekstvalgene Legg til film / Legg til TV-serie, får denne profilen. OK viser appens profiler.',
               'Hvor titler du legger til, lagres. OK viser appens rotmapper og ledig plass.',
               'Begynn å søke etter en tittel så snart den er lagt til.', 'Søket starter med en gang.'],
              'Legg til film / Legg til TV-serie', 'Trenger Radarr eller Sonarr',
              'Legg til film vises i filmbiblioteket og Legg til TV-serie i TV-seriebiblioteket når Radarr eller Sonarr er satt opp ({ps}).'),
    'nl_nl': (['Film toevoegen', 'Serie toevoegen', 'Staat al in %s', 'Toegevoegd aan %s, zoeken gestart', 'Toegevoegd aan %s',
               'Kwaliteitsprofiel', 'Hoofdmap', 'Zoeken bij toevoegen', 'Toevoegen aan %s mislukt', '%s vrij', 'Gedownload',
               'Gezocht', 'Niet bewaakt',
               'Titels die je toevoegt vanaf een persoonspagina of met Film toevoegen / Serie toevoegen in het contextmenu krijgen dit profiel. OK toont de profielen van de app.',
               'Waar toegevoegde titels worden opgeslagen. OK toont de hoofdmappen van de app en hun vrije ruimte.',
               'Meteen naar een titel zoeken zodra die is toegevoegd.', 'Het zoeken begint meteen.'],
              'Film toevoegen / Serie toevoegen', 'Radarr of Sonarr nodig',
              'Film toevoegen verschijnt in de filmbibliotheek en Serie toevoegen in de seriebibliotheek zodra Radarr of Sonarr is ingesteld ({ps}).'),
    'pl_pl': (['Dodaj film', 'Dodaj serial', 'Już jest w %s', 'Dodano do %s, trwa wyszukiwanie', 'Dodano do %s', 'Profil jakości',
               'Folder główny', 'Szukaj po dodaniu', 'Nie można dodać do %s', '%s wolne', 'Pobrane', 'Poszukiwane', 'Niemonitorowane',
               'Tytuły dodane ze strony osoby lub poleceniami Dodaj film / Dodaj serial z menu kontekstowego dostają ten profil. OK pokazuje profile aplikacji.',
               'Gdzie zapisywane są dodane tytuły. OK pokazuje foldery główne aplikacji i wolne miejsce.',
               'Zacznij szukać tytułu zaraz po dodaniu.', 'Wyszukiwanie zacznie się od razu.'],
              'Dodaj film / Dodaj serial', 'Wymaga Radarr lub Sonarr',
              'Dodaj film pojawia się w bibliotece filmów, a Dodaj serial w bibliotece seriali, gdy Radarr lub Sonarr jest skonfigurowany ({ps}).'),
    'pt_br': (['Adicionar filme', 'Adicionar série', 'Já está no %s', 'Adicionado ao %s, buscando', 'Adicionado ao %s',
               'Perfil de qualidade', 'Pasta raiz', 'Buscar ao adicionar', 'Não foi possível adicionar ao %s', '%s livres',
               'Baixado', 'Procurado', 'Não monitorado',
               'Os títulos que você adiciona pela página de uma pessoa ou pelos itens Adicionar filme / Adicionar série do menu de contexto recebem este perfil. OK mostra os perfis do app.',
               'Onde os títulos adicionados são salvos. OK mostra as pastas raiz do app e o espaço livre.',
               'Começar a buscar um título assim que ele for adicionado.', 'A busca começa na hora.'],
              'Adicionar filme / Adicionar série', 'Precisa do Radarr ou do Sonarr',
              'Adicionar filme aparece na biblioteca de filmes e Adicionar série na de séries quando o Radarr ou o Sonarr está configurado ({ps}).'),
    'pt_pt': (['Adicionar filme', 'Adicionar série', 'Já está no %s', 'Adicionado ao %s, a procurar', 'Adicionado ao %s',
               'Perfil de qualidade', 'Pasta raiz', 'Procurar ao adicionar', 'Não foi possível adicionar ao %s', '%s livres',
               'Transferido', 'Procurado', 'Não monitorizado',
               'Os títulos que adiciona a partir da página de uma pessoa ou com Adicionar filme / Adicionar série do menu de contexto recebem este perfil. OK mostra os perfis da aplicação.',
               'Onde os títulos adicionados são guardados. OK mostra as pastas raiz da aplicação e o espaço livre.',
               'Começar a procurar um título assim que é adicionado.', 'A procura começa de imediato.'],
              'Adicionar filme / Adicionar série', 'Precisa do Radarr ou do Sonarr',
              'Adicionar filme aparece na biblioteca de filmes e Adicionar série na de séries quando o Radarr ou o Sonarr está configurado ({ps}).'),
    'ru_ru': (['Добавить фильм', 'Добавить сериал', 'Уже в %s', 'Добавлено в %s, идёт поиск', 'Добавлено в %s', 'Профиль качества',
               'Корневая папка', 'Искать при добавлении', 'Не удалось добавить в %s', 'свободно %s', 'Загружено', 'Разыскивается',
               'Не отслеживается',
               'Названия, добавленные со страницы человека или пунктами «Добавить фильм» / «Добавить сериал» контекстного меню, получают этот профиль. OK показывает профили приложения.',
               'Куда сохраняются добавленные названия. OK показывает корневые папки приложения и свободное место.',
               'Начинать поиск названия сразу после добавления.', 'Поиск начнётся сразу.'],
              'Добавить фильм / Добавить сериал', 'Нужен Radarr или Sonarr',
              '«Добавить фильм» появляется в библиотеке фильмов, а «Добавить сериал» — в библиотеке сериалов, когда настроен Radarr или Sonarr ({ps}).'),
    'sv_se': (['Lägg till film', 'Lägg till tv-serie', 'Finns redan i %s', 'Tillagd i %s, söker', 'Tillagd i %s', 'Kvalitetsprofil',
               'Rotmapp', 'Sök när den läggs till', 'Kunde inte lägga till i %s', '%s ledigt', 'Nedladdad', 'Önskad', 'Inte bevakad',
               'Titlar du lägger till från en personsida eller med Lägg till film / Lägg till tv-serie i snabbmenyn får den här profilen. OK visar appens profiler.',
               'Var titlar du lägger till sparas. OK visar appens rotmappar och ledigt utrymme.',
               'Börja söka efter en titel så fort den lagts till.', 'Sökningen startar direkt.'],
              'Lägg till film / Lägg till tv-serie', 'Kräver Radarr eller Sonarr',
              'Lägg till film visas i filmbiblioteket och Lägg till tv-serie i tv-seriebiblioteket när Radarr eller Sonarr är inställt ({ps}).'),
    'tr_tr': (['Film ekle', 'Dizi ekle', 'Zaten %s içinde', '%s uygulamasına eklendi, aranıyor', '%s uygulamasına eklendi',
               'Kalite profili', 'Kök klasör', 'Eklenince ara', '%s uygulamasına eklenemedi', '%s boş', 'İndirildi', 'Aranıyor',
               'İzlenmiyor',
               'Bir kişi sayfasından ya da bağlam menüsündeki Film ekle / Dizi ekle ile eklediğiniz yapımlar bu profili alır. OK uygulamanın profillerini gösterir.',
               'Eklediğiniz yapımların kaydedildiği yer. OK uygulamanın kök klasörlerini ve boş alanlarını gösterir.',
               'Bir yapım eklenir eklenmez aramaya başla.', 'Arama hemen başlar.'],
              'Film ekle / Dizi ekle', 'Radarr ya da Sonarr gerekir',
              'Radarr ya da Sonarr ayarlandığında ({ps}) Film ekle film kitaplığında, Dizi ekle dizi kitaplığında görünür.'),
    'uk_ua': (['Додати фільм', 'Додати серіал', 'Уже в %s', 'Додано до %s, триває пошук', 'Додано до %s', 'Профіль якості',
               'Коренева тека', 'Шукати після додавання', 'Не вдалося додати до %s', 'вільно %s', 'Завантажено', 'Розшукується',
               'Не відстежується',
               'Назви, додані зі сторінки особи або пунктами «Додати фільм» / «Додати серіал» контекстного меню, отримують цей профіль. OK показує профілі застосунку.',
               'Куди зберігаються додані назви. OK показує кореневі теки застосунку та вільне місце.',
               'Починати пошук назви одразу після додавання.', 'Пошук почнеться одразу.'],
              'Додати фільм / Додати серіал', 'Потрібен Radarr або Sonarr',
              '«Додати фільм» з’являється в бібліотеці фільмів, а «Додати серіал» — у бібліотеці серіалів, коли налаштовано Radarr або Sonarr ({ps}).'),
    'zh_cn': (['添加电影', '添加电视剧', '已在 %s 中', '已添加到 %s，正在搜索', '已添加到 %s', '质量配置', '根文件夹', '添加时搜索',
               '无法添加到 %s', '可用 %s', '已下载', '待获取', '未监控',
               '从人物页面或右键菜单的“添加电影 / 添加电视剧”添加的影片使用此配置。按 OK 列出应用的配置。',
               '添加的影片保存的位置。按 OK 列出应用的根文件夹及其可用空间。',
               '影片添加后立即开始搜索。', '搜索会立即开始。'],
              '添加电影 / 添加电视剧', '需要 Radarr 或 Sonarr',
              '设置好 Radarr 或 Sonarr 后（{ps}），电影媒体库中会出现“添加电影”，电视剧媒体库中会出现“添加电视剧”。'),
    'zh_tw': (['新增電影', '新增影集', '已在 %s 中', '已新增到 %s，正在搜尋', '已新增到 %s', '品質設定檔', '根資料夾', '新增時搜尋',
               '無法新增到 %s', '可用 %s', '已下載', '待取得', '未監控',
               '從人物頁面或右鍵選單的「新增電影 / 新增影集」新增的作品使用此設定檔。按 OK 列出應用程式的設定檔。',
               '新增的作品儲存的位置。按 OK 列出應用程式的根資料夾及可用空間。',
               '作品新增後立即開始搜尋。', '搜尋會立即開始。'],
              '新增電影 / 新增影集', '需要 Radarr 或 Sonarr',
              '設定好 Radarr 或 Sonarr 後（{ps}），電影媒體櫃中會出現「新增電影」，影集媒體櫃中會出現「新增影集」。'),
}


def esc(s):
    return s.replace(chr(92), chr(92) * 2).replace('"', chr(92) + '"')


def unesc(s):
    return s.replace(chr(92) + '"', '"').replace(chr(92) * 2, chr(92))


def get(text, sid):
    """(msgid, msgstr) of an id in a strings.po text."""
    m = re.search(r'msgctxt "#%d"\nmsgid "(.*)"\nmsgstr "(.*)"' % sid, text)
    return (unesc(m.group(1)), unesc(m.group(2))) if m else ('', '')


def put(text, sid, en, tr):
    block = 'msgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"' % (sid, esc(en), esc(tr))
    m = re.search(r'msgctxt "#%d"\nmsgid ".*"\nmsgstr ".*"' % sid, text)
    if m:
        return text[:m.start()] + block + text[m.end():]
    return text.rstrip('\n') + '\n\n' + block + '\n'


def main():
    assert len(T) == 22
    for code, (row, name, needs, extra) in T.items():
        assert len(row) == len(H_IDS), (code, len(row))
        for en, tr in zip(H_EN, row):
            assert en.count('%s') == tr.count('%s'), (code, en, tr)
        assert '{ps}' in extra, code
    for d in sorted(os.listdir(HELPER)):
        p = os.path.join(HELPER, d, 'strings.po')
        t = io.open(p, encoding='utf-8').read()
        code = d.replace('resource.language.', '')
        for i, sid in enumerate(H_IDS):
            t = put(t, sid, H_EN[i], '' if code == 'en_gb' else T[code][0][i])
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
    for d in sorted(os.listdir(SKIN)):
        p = os.path.join(SKIN, d, 'strings.po')
        t = io.open(p, encoding='utf-8').read()
        code = d.replace('resource.language.', '')
        ps_id, ps_tr = get(io.open(os.path.join(HELPER, d, 'strings.po'), encoding='utf-8').read(), 32030)
        note_id, note_tr = get(t, 32364)
        new_en = note_id + ' ' + EXTRA_EN.format(ps=ps_id)
        if code == 'en_gb':
            name, needs, new_tr = '', '', ''
        else:
            _row, name, needs, extra = T[code]
            new_tr = (note_tr or note_id) + ('' if code in ('ja_jp', 'zh_cn', 'zh_tw') else ' ') + extra.format(ps=ps_tr or ps_id)
        t = put(t, 32920, S_EN[32920], name)
        t = put(t, 32921, new_en, new_tr)
        t = put(t, 32922, S_EN[32922], needs)
        io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print('helper %d-%d, skin 32920-32922 in %d / %d languages' % (H_IDS[0], H_IDS[-1], len(os.listdir(HELPER)), len(os.listdir(SKIN))))


if __name__ == '__main__':
    main()
