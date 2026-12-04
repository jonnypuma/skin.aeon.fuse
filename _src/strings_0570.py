# -*- coding: utf-8 -*-
"""0.57.0 strings 32845-32864, all 23 languages: the music overlay round 2 (stripplayer_0570.py) and Pictures > Showcase
(picshow_0570.py, helper picshow.py). Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = list(range(32845, 32865))
EN = ['Previous track', 'Back to the start, again for the one before', 'the song stops where it is; OK again plays on',
      'the song plays on from where it stopped', 'The artist playing, in the library', 'The album playing, in the library',
      'The full Now playing window', 'Back closes the overlay  ·  the library stays where it was', 'Showcase folder view',
      'Photo wall', 'Film strip',
      'Pictures > Showcase: how a folder of photos opens. Photo wall: every photo as a tile. Film strip: one photo large '
      'beside its facts, the folder as a strip along the foot. Mosaic: the photos at their own shape.',
      'folders', 'folder', 'Up  the side strip   ·   Left / Right  the folders   ·   OK  open the folder',
      'OK  full screen   ·   Back  the showcase', 'Left / Right  the photos   ·   OK  full screen', 'Camera', 'Exposure',
      'This folder']
T = {
    'cs_cz': ['Předchozí skladba', 'Zpět na začátek, znovu na předchozí', 'skladba se zastaví, kde je; OK znovu hraje dál',
              'skladba hraje dál, kde se zastavila', 'Hraný interpret v knihovně', 'Hrané album v knihovně', 'Celé okno Právě hraje',
              'Zpět zavře panel  ·  knihovna zůstane, kde byla', 'Zobrazení složky ve Výstavce', 'Stěna fotek', 'Filmový pás',
              'Obrázky > Výstavka: jak se otevře složka s fotkami. Stěna fotek: každá fotka jako dlaždice. Filmový pás: jedna fotka '
              'velká vedle údajů, složka jako pás dole. Mozaika: fotky v jejich vlastním tvaru.',
              'složek', 'složka', 'Nahoru  boční lišta   ·   Vlevo / Vpravo  složky   ·   OK  otevřít složku',
              'OK  celá obrazovka   ·   Zpět  výstavka', 'Vlevo / Vpravo  fotky   ·   OK  celá obrazovka', 'Fotoaparát', 'Expozice',
              'Tato složka'],
    'da_dk': ['Forrige nummer', 'Tilbage til start, igen for det forrige', 'sangen stopper, hvor den er; OK igen spiller videre',
              'sangen spiller videre, hvor den stoppede', 'Kunstneren, der spiller, i biblioteket', 'Albummet, der spiller, i biblioteket',
              'Hele Afspilles nu-vinduet', 'Tilbage lukker panelet  ·  biblioteket bliver, hvor det var', 'Showcase-mappevisning',
              'Fotovæg', 'Filmstrimmel',
              'Billeder > Showcase: hvordan en mappe med fotos åbner. Fotovæg: hvert foto som en flise. Filmstrimmel: ét foto stort '
              'ved siden af dets data, mappen som en strimmel forneden. Mosaik: fotoene i deres egen form.',
              'mapper', 'mappe', 'Op  sidebjælken   ·   Venstre / Højre  mapperne   ·   OK  åbn mappen',
              'OK  fuld skærm   ·   Tilbage  showcase', 'Venstre / Højre  fotoene   ·   OK  fuld skærm', 'Kamera', 'Eksponering',
              'Denne mappe'],
    'de_de': ['Vorheriger Titel', 'Zurück zum Anfang, erneut für den davor', 'der Song hält an, wo er ist; OK erneut spielt weiter',
              'der Song spielt weiter, wo er angehalten wurde', 'Der laufende Interpret in der Bibliothek', 'Das laufende Album in der Bibliothek',
              'Das ganze „Läuft gerade“-Fenster', 'Zurück schließt das Panel  ·  die Bibliothek bleibt, wo sie war', 'Showcase-Ordneransicht',
              'Fotowand', 'Filmstreifen',
              'Bilder > Showcase: wie ein Ordner mit Fotos öffnet. Fotowand: jedes Foto als Kachel. Filmstreifen: ein Foto groß neben '
              'seinen Daten, der Ordner als Streifen unten. Mosaik: die Fotos in ihrer eigenen Form.',
              'Ordner', 'Ordner', 'Hoch  die Seitenleiste   ·   Links / Rechts  die Ordner   ·   OK  Ordner öffnen',
              'OK  Vollbild   ·   Zurück  Showcase', 'Links / Rechts  die Fotos   ·   OK  Vollbild', 'Kamera', 'Belichtung',
              'Dieser Ordner'],
    'el_gr': ['Προηγούμενο κομμάτι', 'Πίσω στην αρχή, ξανά για το προηγούμενο', 'το τραγούδι σταματά εκεί που είναι· OK ξανά συνεχίζει',
              'το τραγούδι συνεχίζει από εκεί που σταμάτησε', 'Ο καλλιτέχνης που παίζει, στη βιβλιοθήκη', 'Το άλμπουμ που παίζει, στη βιβλιοθήκη',
              'Ολόκληρο το παράθυρο Αναπαραγωγή τώρα', 'Το Πίσω κλείνει το πάνελ  ·  η βιβλιοθήκη μένει όπου ήταν', 'Προβολή φακέλου Showcase',
              'Τοίχος φωτογραφιών', 'Φιλμ',
              'Εικόνες > Showcase: πώς ανοίγει ένας φάκελος φωτογραφιών. Τοίχος φωτογραφιών: κάθε φωτογραφία ως πλακίδιο. Φιλμ: μία '
              'φωτογραφία μεγάλη δίπλα στα στοιχεία της, ο φάκελος ως λωρίδα κάτω. Μωσαϊκό: οι φωτογραφίες στο δικό τους σχήμα.',
              'φάκελοι', 'φάκελος', 'Πάνω  η πλαϊνή μπάρα   ·   Αριστερά / Δεξιά  οι φάκελοι   ·   OK  άνοιγμα φακέλου',
              'OK  πλήρης οθόνη   ·   Πίσω  το showcase', 'Αριστερά / Δεξιά  οι φωτογραφίες   ·   OK  πλήρης οθόνη', 'Κάμερα', 'Έκθεση',
              'Αυτός ο φάκελος'],
    'es_es': ['Pista anterior', 'Vuelve al principio, otra vez para la anterior', 'la canción se detiene donde está; OK de nuevo sigue',
              'la canción sigue desde donde se detuvo', 'El artista que suena, en la biblioteca', 'El álbum que suena, en la biblioteca',
              'La ventana completa de Reproduciendo', 'Atrás cierra el panel  ·  la biblioteca queda donde estaba', 'Vista de carpeta del Showcase',
              'Muro de fotos', 'Tira de película',
              'Imágenes > Showcase: cómo se abre una carpeta de fotos. Muro de fotos: cada foto como mosaico. Tira de película: una foto '
              'grande junto a sus datos, la carpeta como tira abajo. Mosaico: las fotos con su propia forma.',
              'carpetas', 'carpeta', 'Arriba  la barra lateral   ·   Izquierda / Derecha  las carpetas   ·   OK  abrir la carpeta',
              'OK  pantalla completa   ·   Atrás  el showcase', 'Izquierda / Derecha  las fotos   ·   OK  pantalla completa', 'Cámara', 'Exposición',
              'Esta carpeta'],
    'fi_fi': ['Edellinen kappale', 'Alkuun, uudelleen edelliseen', 'kappale pysähtyy kohtaansa; OK uudelleen jatkaa',
              'kappale jatkuu siitä, mihin se pysähtyi', 'Soiva esittäjä kirjastossa', 'Soiva albumi kirjastossa',
              'Koko Nyt toistetaan -ikkuna', 'Takaisin sulkee paneelin  ·  kirjasto jää paikalleen', 'Showcase-kansionäkymä',
              'Kuvaseinä', 'Filminauha',
              'Kuvat > Showcase: miten kuvakansio avautuu. Kuvaseinä: jokainen kuva ruutuna. Filminauha: yksi kuva suurena tietojensa '
              'vieressä, kansio nauhana alhaalla. Mosaiikki: kuvat omassa muodossaan.',
              'kansiota', 'kansio', 'Ylös  sivupalkki   ·   Vasen / Oikea  kansiot   ·   OK  avaa kansio',
              'OK  koko näyttö   ·   Takaisin  showcase', 'Vasen / Oikea  kuvat   ·   OK  koko näyttö', 'Kamera', 'Valotus',
              'Tämä kansio'],
    'fr_fr': ['Piste précédente', 'Retour au début, encore pour la précédente', 'le morceau s’arrête où il est ; OK à nouveau reprend',
              'le morceau reprend là où il s’était arrêté', 'L’artiste en cours, dans la médiathèque', 'L’album en cours, dans la médiathèque',
              'La fenêtre Lecture en cours complète', 'Retour ferme le panneau  ·  la médiathèque reste où elle était', 'Vue dossier du Showcase',
              'Mur de photos', 'Pellicule',
              'Images > Showcase : comment s’ouvre un dossier de photos. Mur de photos : chaque photo en vignette. Pellicule : une photo '
              'en grand à côté de ses infos, le dossier en bande en bas. Mosaïque : les photos dans leur propre format.',
              'dossiers', 'dossier', 'Haut  la barre latérale   ·   Gauche / Droite  les dossiers   ·   OK  ouvrir le dossier',
              'OK  plein écran   ·   Retour  le showcase', 'Gauche / Droite  les photos   ·   OK  plein écran', 'Appareil', 'Exposition',
              'Ce dossier'],
    'hu_hu': ['Előző szám', 'Vissza az elejére, újra az előzőhöz', 'a dal ott megáll, ahol tart; OK újra folytatja',
              'a dal ott folytatódik, ahol megállt', 'A játszott előadó a könyvtárban', 'A játszott album a könyvtárban',
              'A teljes Most játszott ablak', 'A Vissza bezárja a panelt  ·  a könyvtár ott marad, ahol volt', 'Showcase mappanézet',
              'Fotófal', 'Filmszalag',
              'Képek > Showcase: hogyan nyílik meg egy fotómappa. Fotófal: minden fotó csempeként. Filmszalag: egy fotó nagyban az adatai '
              'mellett, a mappa szalagként alul. Mozaik: a fotók a saját alakjukban.',
              'mappa', 'mappa', 'Fel  az oldalsáv   ·   Balra / Jobbra  a mappák   ·   OK  mappa megnyitása',
              'OK  teljes képernyő   ·   Vissza  a showcase', 'Balra / Jobbra  a fotók   ·   OK  teljes képernyő', 'Fényképezőgép', 'Expozíció',
              'Ez a mappa'],
    'it_it': ['Traccia precedente', 'Torna all’inizio, di nuovo per la precedente', 'il brano si ferma dov’è; OK di nuovo riprende',
              'il brano riprende da dove si era fermato', 'L’artista in riproduzione, nella libreria', 'L’album in riproduzione, nella libreria',
              'La finestra In riproduzione completa', 'Indietro chiude il pannello  ·  la libreria resta dov’era', 'Vista cartella dello Showcase',
              'Muro di foto', 'Pellicola',
              'Immagini > Showcase: come si apre una cartella di foto. Muro di foto: ogni foto come riquadro. Pellicola: una foto grande '
              'accanto ai suoi dati, la cartella come striscia in basso. Mosaico: le foto nella loro forma.',
              'cartelle', 'cartella', 'Su  la barra laterale   ·   Sinistra / Destra  le cartelle   ·   OK  apri la cartella',
              'OK  schermo intero   ·   Indietro  lo showcase', 'Sinistra / Destra  le foto   ·   OK  schermo intero', 'Fotocamera', 'Esposizione',
              'Questa cartella'],
    'ja_jp': ['前のトラック', '曲の最初へ、もう一度で前の曲へ', '曲はその場で止まります。もう一度 OK で再開',
              '止まったところから曲を再開', '再生中のアーティストをライブラリで', '再生中のアルバムをライブラリで',
              '再生中ウィンドウ全体', '戻るでパネルを閉じる  ·  ライブラリはそのまま', 'ショーケースのフォルダー表示',
              'フォトウォール', 'フィルムストリップ',
              'ピクチャー > ショーケース: 写真フォルダーの開き方。フォトウォール: 写真をタイルで表示。フィルムストリップ: 1 枚を大きく情報の横に、'
              'フォルダーを下の帯で表示。モザイク: 写真を元の形で表示。',
              'フォルダー', 'フォルダー', '上  サイドバー   ·   左 / 右  フォルダー   ·   OK  フォルダーを開く',
              'OK  全画面   ·   戻る  ショーケース', '左 / 右  写真   ·   OK  全画面', 'カメラ', '露出',
              'このフォルダー'],
    'ko_kr': ['이전 트랙', '처음으로, 한 번 더 누르면 이전 곡', '곡이 그 자리에서 멈춥니다. 다시 OK를 누르면 계속',
              '멈춘 곳에서 곡을 계속 재생', '재생 중인 아티스트를 라이브러리에서', '재생 중인 앨범을 라이브러리에서',
              '전체 지금 재생 중 화면', '뒤로를 누르면 패널이 닫힘  ·  라이브러리는 그대로', '쇼케이스 폴더 보기',
              '사진 벽', '필름 스트립',
              '사진 > 쇼케이스: 사진 폴더가 열리는 방식. 사진 벽: 모든 사진을 타일로. 필름 스트립: 사진 한 장을 크게 정보 옆에, '
              '폴더는 아래 띠로. 모자이크: 사진을 원래 모양으로.',
              '폴더', '폴더', '위  사이드 바   ·   왼쪽 / 오른쪽  폴더   ·   OK  폴더 열기',
              'OK  전체 화면   ·   뒤로  쇼케이스', '왼쪽 / 오른쪽  사진   ·   OK  전체 화면', '카메라', '노출',
              '이 폴더'],
    'nb_no': ['Forrige spor', 'Tilbake til start, igjen for det forrige', 'sangen stopper der den er; OK igjen spiller videre',
              'sangen spiller videre der den stoppet', 'Artisten som spilles, i biblioteket', 'Albumet som spilles, i biblioteket',
              'Hele Spilles nå-vinduet', 'Tilbake lukker panelet  ·  biblioteket blir der det var', 'Showcase-mappevisning',
              'Fotovegg', 'Filmstripe',
              'Bilder > Showcase: hvordan en mappe med bilder åpner. Fotovegg: hvert bilde som en flis. Filmstripe: ett bilde stort ved '
              'siden av dataene, mappen som en stripe nederst. Mosaikk: bildene i sin egen form.',
              'mapper', 'mappe', 'Opp  sidelinjen   ·   Venstre / Høyre  mappene   ·   OK  åpne mappen',
              'OK  fullskjerm   ·   Tilbake  showcase', 'Venstre / Høyre  bildene   ·   OK  fullskjerm', 'Kamera', 'Eksponering',
              'Denne mappen'],
    'nl_nl': ['Vorig nummer', 'Terug naar het begin, nog eens voor het vorige', 'het nummer stopt waar het is; OK opnieuw speelt verder',
              'het nummer speelt verder waar het stopte', 'De artiest die speelt, in de bibliotheek', 'Het album dat speelt, in de bibliotheek',
              'Het volledige Speelt nu-venster', 'Terug sluit het paneel  ·  de bibliotheek blijft waar hij was', 'Showcase-mapweergave',
              'Fotomuur', 'Filmstrip',
              'Afbeeldingen > Showcase: hoe een map met foto\'s opent. Fotomuur: elke foto als tegel. Filmstrip: één foto groot naast de '
              'gegevens, de map als strook onderaan. Mozaïek: de foto\'s in hun eigen vorm.',
              'mappen', 'map', 'Omhoog  de zijbalk   ·   Links / Rechts  de mappen   ·   OK  map openen',
              'OK  volledig scherm   ·   Terug  de showcase', 'Links / Rechts  de foto\'s   ·   OK  volledig scherm', 'Camera', 'Belichting',
              'Deze map'],
    'pl_pl': ['Poprzedni utwór', 'Wróć na początek, ponownie do poprzedniego', 'utwór zatrzymuje się tam, gdzie jest; OK ponownie gra dalej',
              'utwór gra dalej od miejsca zatrzymania', 'Odtwarzany wykonawca w bibliotece', 'Odtwarzany album w bibliotece',
              'Pełne okno Teraz odtwarzane', 'Wstecz zamyka panel  ·  biblioteka zostaje, gdzie była', 'Widok folderu w Showcase',
              'Ściana zdjęć', 'Taśma filmowa',
              'Obrazy > Showcase: jak otwiera się folder ze zdjęciami. Ściana zdjęć: każde zdjęcie jako kafelek. Taśma filmowa: jedno '
              'zdjęcie duże obok jego danych, folder jako pasek na dole. Mozaika: zdjęcia w ich własnym kształcie.',
              'folderów', 'folder', 'W górę  pasek boczny   ·   W lewo / W prawo  foldery   ·   OK  otwórz folder',
              'OK  pełny ekran   ·   Wstecz  showcase', 'W lewo / W prawo  zdjęcia   ·   OK  pełny ekran', 'Aparat', 'Ekspozycja',
              'Ten folder'],
    'pt_br': ['Faixa anterior', 'Volta ao início, de novo para a anterior', 'a música para onde está; OK de novo continua',
              'a música continua de onde parou', 'O artista tocando, na biblioteca', 'O álbum tocando, na biblioteca',
              'A janela completa de Tocando agora', 'Voltar fecha o painel  ·  a biblioteca fica onde estava', 'Visualização de pasta do Showcase',
              'Mural de fotos', 'Faixa de filme',
              'Imagens > Showcase: como uma pasta de fotos abre. Mural de fotos: cada foto como bloco. Faixa de filme: uma foto grande ao '
              'lado das informações, a pasta como faixa embaixo. Mosaico: as fotos no próprio formato.',
              'pastas', 'pasta', 'Cima  a barra lateral   ·   Esquerda / Direita  as pastas   ·   OK  abrir a pasta',
              'OK  tela cheia   ·   Voltar  o showcase', 'Esquerda / Direita  as fotos   ·   OK  tela cheia', 'Câmera', 'Exposição',
              'Esta pasta'],
    'pt_pt': ['Faixa anterior', 'Volta ao início, de novo para a anterior', 'a música para onde está; OK de novo continua',
              'a música continua de onde parou', 'O artista a tocar, na biblioteca', 'O álbum a tocar, na biblioteca',
              'A janela completa de A reproduzir', 'Voltar fecha o painel  ·  a biblioteca fica onde estava', 'Vista de pasta do Showcase',
              'Mural de fotos', 'Película',
              'Imagens > Showcase: como abre uma pasta de fotos. Mural de fotos: cada foto como mosaico. Película: uma foto grande ao lado '
              'dos dados, a pasta como faixa em baixo. Mosaico: as fotos na sua própria forma.',
              'pastas', 'pasta', 'Cima  a barra lateral   ·   Esquerda / Direita  as pastas   ·   OK  abrir a pasta',
              'OK  ecrã inteiro   ·   Voltar  o showcase', 'Esquerda / Direita  as fotos   ·   OK  ecrã inteiro', 'Câmara', 'Exposição',
              'Esta pasta'],
    'ru_ru': ['Предыдущий трек', 'В начало, ещё раз — к предыдущему', 'песня останавливается на месте; OK снова — играет дальше',
              'песня играет дальше с места остановки', 'Играющий исполнитель в медиатеке', 'Играющий альбом в медиатеке',
              'Полное окно «Сейчас играет»', 'Назад закрывает панель  ·  медиатека остаётся на месте', 'Вид папки в Showcase',
              'Стена фото', 'Плёнка',
              'Изображения > Showcase: как открывается папка с фото. Стена фото: каждое фото плиткой. Плёнка: одно фото крупно рядом с '
              'данными, папка лентой внизу. Мозаика: фото в их собственной форме.',
              'папок', 'папка', 'Вверх  боковая панель   ·   Влево / Вправо  папки   ·   OK  открыть папку',
              'OK  во весь экран   ·   Назад  showcase', 'Влево / Вправо  фото   ·   OK  во весь экран', 'Камера', 'Экспозиция',
              'Эта папка'],
    'sv_se': ['Föregående spår', 'Tillbaka till början, igen för det föregående', 'låten stannar där den är; OK igen spelar vidare',
              'låten spelar vidare där den stannade', 'Artisten som spelas, i biblioteket', 'Albumet som spelas, i biblioteket',
              'Hela Spelas nu-fönstret', 'Bakåt stänger panelen  ·  biblioteket stannar där det var', 'Showcase-mappvy',
              'Fotovägg', 'Filmremsa',
              'Bilder > Showcase: hur en mapp med foton öppnas. Fotovägg: varje foto som en ruta. Filmremsa: ett foto stort bredvid dess '
              'uppgifter, mappen som en remsa längst ned. Mosaik: fotona i sin egen form.',
              'mappar', 'mapp', 'Upp  sidofältet   ·   Vänster / Höger  mapparna   ·   OK  öppna mappen',
              'OK  helskärm   ·   Bakåt  showcase', 'Vänster / Höger  fotona   ·   OK  helskärm', 'Kamera', 'Exponering',
              'Den här mappen'],
    'tr_tr': ['Önceki parça', 'Başa dön, bir daha önceki parçaya', 'şarkı olduğu yerde durur; tekrar OK devam eder',
              'şarkı durduğu yerden devam eder', 'Çalan sanatçı, kütüphanede', 'Çalan albüm, kütüphanede',
              'Tam Şimdi çalınıyor penceresi', 'Geri paneli kapatır  ·  kütüphane olduğu yerde kalır', 'Showcase klasör görünümü',
              'Fotoğraf duvarı', 'Film şeridi',
              'Resimler > Showcase: bir fotoğraf klasörünün nasıl açıldığı. Fotoğraf duvarı: her fotoğraf bir karo. Film şeridi: bir '
              'fotoğraf büyük, bilgilerinin yanında, klasör altta şerit. Mozaik: fotoğraflar kendi şekilleriyle.',
              'klasör', 'klasör', 'Yukarı  yan çubuk   ·   Sol / Sağ  klasörler   ·   OK  klasörü aç',
              'OK  tam ekran   ·   Geri  showcase', 'Sol / Sağ  fotoğraflar   ·   OK  tam ekran', 'Kamera', 'Pozlama',
              'Bu klasör'],
    'uk_ua': ['Попередній трек', 'На початок, ще раз — до попереднього', 'пісня зупиняється на місці; OK знову — грає далі',
              'пісня грає далі з місця зупинки', 'Виконавець, що грає, у медіатеці', 'Альбом, що грає, у медіатеці',
              'Повне вікно «Зараз грає»', 'Назад закриває панель  ·  медіатека лишається на місці', 'Вигляд теки в Showcase',
              'Стіна фото', 'Плівка',
              'Зображення > Showcase: як відкривається тека з фото. Стіна фото: кожне фото плиткою. Плівка: одне фото велике поруч із '
              'даними, тека стрічкою внизу. Мозаїка: фото у власній формі.',
              'тек', 'тека', 'Вгору  бічна панель   ·   Ліворуч / Праворуч  теки   ·   OK  відкрити теку',
              'OK  на весь екран   ·   Назад  showcase', 'Ліворуч / Праворуч  фото   ·   OK  на весь екран', 'Камера', 'Експозиція',
              'Ця тека'],
    'zh_cn': ['上一首', '回到开头,再按一次到上一首', '歌曲停在原处;再按 OK 继续播放',
              '歌曲从停下的地方继续', '媒体库中正在播放的艺术家', '媒体库中正在播放的专辑',
              '完整的正在播放窗口', '返回关闭面板  ·  媒体库保持原位', '展示柜文件夹视图',
              '照片墙', '胶片条',
              '图片 > 展示柜:照片文件夹的打开方式。照片墙:每张照片一个方块。胶片条:一张照片大图显示在信息旁,文件夹为底部的条带。'
              '马赛克:照片保持原始形状。',
              '个文件夹', '个文件夹', '上  侧边栏   ·   左 / 右  文件夹   ·   OK  打开文件夹',
              'OK  全屏   ·   返回  展示柜', '左 / 右  照片   ·   OK  全屏', '相机', '曝光',
              '此文件夹'],
    'zh_tw': ['上一首', '回到開頭,再按一次到上一首', '歌曲停在原處;再按 OK 繼續播放',
              '歌曲從停下的地方繼續', '媒體庫中正在播放的演出者', '媒體庫中正在播放的專輯',
              '完整的正在播放視窗', '返回關閉面板  ·  媒體庫維持原位', '展示櫃資料夾檢視',
              '照片牆', '膠卷條',
              '圖片 > 展示櫃:照片資料夾的開啟方式。照片牆:每張照片一個方塊。膠卷條:一張照片大圖顯示在資訊旁,資料夾為底部的條帶。'
              '馬賽克:照片保持原始形狀。',
              '個資料夾', '個資料夾', '上  側邊欄   ·   左 / 右  資料夾   ·   OK  開啟資料夾',
              'OK  全螢幕   ·   返回  展示櫃', '左 / 右  照片   ·   OK  全螢幕', '相機', '曝光',
              '此資料夾'],
}


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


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
    print('strings 32845-32864 in %d languages' % len(os.listdir(L)))


if __name__ == '__main__':
    main()
