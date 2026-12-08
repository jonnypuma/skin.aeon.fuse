# -*- coding: utf-8 -*-
"""0.57.5 strings 32883-32893, all 23 languages: Skin settings > Sounds (sounds_0575.py, helper sounds.py).
The rows also use Kodi's own strings: 34120 Play GUI sounds, 34122 Always, 34123 Never, 13376 Volume; Glass is 32429.
Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = list(range(32883, 32894))
EN = ['Sounds',
      'Sound set',
      'Felt',
      'Droplet',
      'Marimba',
      'Tick',
      'Not while playing',
      "The sounds Kodi makes when you move, press OK and go back. In the open row Left / Right plays each set; OK keeps it. Kodi is Kodi's own set.",
      "When the interface sounds play: not while something plays (Kodi's default), always, or never. With Never the set and volume rows are dimmed.",
      'How loud the interface sounds are next to what is playing.',
      'This sound set is not installed: %s']
T = {
    'cs_cz': ['Zvuky', 'Sada zvuků', 'Plsť', 'Kapka', 'Marimba', 'Tikání', 'Ne během přehrávání',
              'Zvuky, které Kodi vydává při pohybu, stisku OK a návratu zpět. V otevřeném řádku přehraje Vlevo / Vpravo každou sadu; OK ji ponechá. Kodi je vlastní sada Kodi.',
              'Kdy se zvuky rozhraní přehrávají: ne během přehrávání (výchozí v Kodi), vždy, nebo nikdy. Při Nikdy jsou řádky sady a hlasitosti ztlumené.',
              'Jak hlasité jsou zvuky rozhraní vedle toho, co se přehrává.',
              'Tato sada zvuků není nainstalovaná: %s'],
    'da_dk': ['Lyde', 'Lydsæt', 'Filt', 'Dråbe', 'Marimba', 'Tik', 'Ikke under afspilning',
              'Lydene Kodi laver, når du flytter, trykker OK og går tilbage. I den åbne række afspiller Venstre / Højre hvert sæt; OK beholder det. Kodi er Kodis eget sæt.',
              'Hvornår brugerfladens lyde afspilles: ikke mens noget afspilles (Kodis standard), altid eller aldrig. Med Aldrig er rækkerne for sæt og lydstyrke nedtonet.',
              'Hvor høje brugerfladens lyde er i forhold til det, der afspilles.',
              'Dette lydsæt er ikke installeret: %s'],
    'de_de': ['Klänge', 'Klangset', 'Filz', 'Tropfen', 'Marimba', 'Ticken', 'Nicht während der Wiedergabe',
              'Die Klänge, die Kodi beim Bewegen, bei OK und beim Zurückgehen macht. In der geöffneten Zeile spielt Links / Rechts jedes Set an; OK behält es. Kodi ist Kodis eigenes Set.',
              'Wann die Oberflächenklänge spielen: nicht während einer Wiedergabe (Kodis Standard), immer oder nie. Bei Nie sind die Zeilen für Set und Lautstärke abgeblendet.',
              'Wie laut die Oberflächenklänge neben der Wiedergabe sind.',
              'Dieses Klangset ist nicht installiert: %s'],
    'el_gr': ['Ήχοι', 'Σετ ήχων', 'Τσόχα', 'Σταγόνα', 'Μαρίμπα', 'Τικ', 'Όχι κατά την αναπαραγωγή',
              'Οι ήχοι που κάνει το Kodi όταν μετακινείστε, πατάτε OK και επιστρέφετε. Στην ανοιχτή γραμμή το Αριστερά / Δεξιά παίζει κάθε σετ· το OK το κρατά. Το Kodi είναι το δικό σετ του Kodi.',
              'Πότε παίζουν οι ήχοι του περιβάλλοντος: όχι όσο παίζει κάτι (προεπιλογή του Kodi), πάντα ή ποτέ. Με το Ποτέ οι γραμμές σετ και έντασης είναι αχνές.',
              'Πόσο δυνατά ακούγονται οι ήχοι του περιβάλλοντος σε σχέση με ό,τι παίζει.',
              'Αυτό το σετ ήχων δεν είναι εγκατεστημένο: %s'],
    'es_es': ['Sonidos', 'Juego de sonidos', 'Fieltro', 'Gota', 'Marimba', 'Tictac', 'No durante la reproducción',
              'Los sonidos que hace Kodi al moverte, pulsar OK y volver. En la fila abierta, Izquierda / Derecha reproduce cada juego; OK lo conserva. Kodi es el juego propio de Kodi.',
              'Cuándo suenan los sonidos de la interfaz: no mientras algo se reproduce (lo predeterminado de Kodi), siempre o nunca. Con Nunca, las filas de juego y volumen se atenúan.',
              'Lo fuerte que suenan los sonidos de la interfaz junto a lo que se reproduce.',
              'Este juego de sonidos no está instalado: %s'],
    'fi_fi': ['Äänet', 'Äänisarja', 'Huopa', 'Pisara', 'Marimba', 'Tikitys', 'Ei toiston aikana',
              'Äänet, joita Kodi soittaa, kun liikut, painat OK:ta ja palaat. Avoimella rivillä Vasen / Oikea soittaa kunkin sarjan; OK pitää sen. Kodi on Kodin oma sarja.',
              'Milloin käyttöliittymän äänet soivat: ei toiston aikana (Kodin oletus), aina tai ei koskaan. Kun valittuna on Ei koskaan, sarja- ja äänenvoimakkuusrivit ovat himmeinä.',
              'Kuinka kovaa käyttöliittymän äänet soivat toistettavaan nähden.',
              'Tätä äänisarjaa ei ole asennettu: %s'],
    'fr_fr': ['Sons', 'Jeu de sons', 'Feutre', 'Goutte', 'Marimba', 'Tic-tac', 'Pas pendant la lecture',
              'Les sons que fait Kodi quand vous vous déplacez, appuyez sur OK et revenez en arrière. Dans la ligne ouverte, Gauche / Droite joue chaque jeu ; OK le garde. Kodi est le jeu propre à Kodi.',
              "Quand les sons de l'interface jouent : pas pendant une lecture (par défaut dans Kodi), toujours ou jamais. Avec Jamais, les lignes du jeu et du volume sont estompées.",
              "Le volume des sons de l'interface par rapport à ce qui est lu.",
              "Ce jeu de sons n'est pas installé : %s"],
    'hu_hu': ['Hangok', 'Hangkészlet', 'Filc', 'Csepp', 'Marimba', 'Ketyegés', 'Lejátszás közben nem',
              'A hangok, amelyeket a Kodi léptetéskor, OK megnyomásakor és visszalépéskor ad. A nyitott sorban a Balra / Jobbra minden készletet lejátszik; az OK megtartja. A Kodi a Kodi saját készlete.',
              'Mikor szólnak a felület hangjai: lejátszás közben nem (a Kodi alapértéke), mindig vagy soha. Soha esetén a készlet és a hangerő sora halványan látszik.',
              'Milyen hangosak a felület hangjai a lejátszott tartalomhoz képest.',
              'Ez a hangkészlet nincs telepítve: %s'],
    'it_it': ['Suoni', 'Set di suoni', 'Feltro', 'Goccia', 'Marimba', 'Tic', 'Non durante la riproduzione',
              'I suoni che Kodi fa quando ti sposti, premi OK e torni indietro. Nella riga aperta Sinistra / Destra fa sentire ogni set; OK lo tiene. Kodi è il set proprio di Kodi.',
              "Quando suonano i suoni dell'interfaccia: non durante la riproduzione (predefinito di Kodi), sempre o mai. Con Mai le righe del set e del volume sono attenuate.",
              "Quanto sono forti i suoni dell'interfaccia rispetto a ciò che è in riproduzione.",
              'Questo set di suoni non è installato: %s'],
    'ja_jp': ['サウンド', 'サウンドセット', 'フェルト', 'しずく', 'マリンバ', 'ティック', '再生中は鳴らさない',
              '移動、OK、戻るのときに Kodi が鳴らす音です。開いた行では左右で各セットを試聴し、OK で決定します。Kodi は Kodi 標準のセットです。',
              'インターフェース音を鳴らすタイミング：再生中は鳴らさない（Kodi の既定）、常に、鳴らさない。鳴らさない設定の間はセットと音量の行が淡く表示されます。',
              '再生中の音に対するインターフェース音の大きさです。',
              'このサウンドセットはインストールされていません: %s'],
    'ko_kr': ['소리', '소리 세트', '펠트', '물방울', '마림바', '틱', '재생 중에는 안 함',
              '이동하거나 OK를 누르거나 뒤로 갈 때 Kodi가 내는 소리입니다. 열린 행에서 왼쪽 / 오른쪽으로 각 세트를 들어 보고 OK로 정합니다. Kodi는 Kodi 기본 세트입니다.',
              '인터페이스 소리가 나는 때: 재생 중에는 안 함(Kodi 기본값), 항상, 사용 안 함. 사용 안 함이면 세트와 볼륨 행이 흐리게 표시됩니다.',
              '재생 중인 소리에 비해 인터페이스 소리가 얼마나 큰지 정합니다.',
              '이 소리 세트가 설치되어 있지 않습니다: %s'],
    'nb_no': ['Lyder', 'Lydsett', 'Filt', 'Dråpe', 'Marimba', 'Tikk', 'Ikke under avspilling',
              'Lydene Kodi lager når du flytter deg, trykker OK og går tilbake. I den åpne raden spiller Venstre / Høyre hvert sett; OK beholder det. Kodi er Kodis eget sett.',
              'Når grensesnittlydene spilles: ikke mens noe spilles av (Kodis standard), alltid eller aldri. Med Aldri er radene for sett og volum dempet.',
              'Hvor høye grensesnittlydene er i forhold til det som spilles av.',
              'Dette lydsettet er ikke installert: %s'],
    'nl_nl': ['Geluiden', 'Geluidenset', 'Vilt', 'Druppel', 'Marimba', 'Tik', 'Niet tijdens afspelen',
              "De geluiden die Kodi maakt als je beweegt, op OK drukt en teruggaat. In de geopende rij laat Links / Rechts elke set horen; OK houdt hem. Kodi is Kodi's eigen set.",
              "Wanneer de interfacegeluiden klinken: niet tijdens het afspelen (Kodi's standaard), altijd of nooit. Bij Nooit zijn de rijen voor set en volume gedimd.",
              'Hoe luid de interfacegeluiden zijn naast wat er speelt.',
              'Deze geluidenset is niet geïnstalleerd: %s'],
    'pl_pl': ['Dźwięki', 'Zestaw dźwięków', 'Filc', 'Kropla', 'Marimba', 'Tykanie', 'Nie podczas odtwarzania',
              'Dźwięki, które Kodi wydaje przy przechodzeniu, naciśnięciu OK i cofaniu. W otwartym wierszu Lewo / Prawo odtwarza każdy zestaw; OK go zatrzymuje. Kodi to własny zestaw Kodi.',
              'Kiedy grają dźwięki interfejsu: nie podczas odtwarzania (domyślnie w Kodi), zawsze lub nigdy. Przy Nigdy wiersze zestawu i głośności są przygaszone.',
              'Jak głośne są dźwięki interfejsu w porównaniu z tym, co jest odtwarzane.',
              'Ten zestaw dźwięków nie jest zainstalowany: %s'],
    'pt_br': ['Sons', 'Conjunto de sons', 'Feltro', 'Gota', 'Marimba', 'Tique', 'Não durante a reprodução',
              'Os sons que o Kodi faz quando você se move, pressiona OK e volta. Na linha aberta, Esquerda / Direita toca cada conjunto; OK o mantém. Kodi é o conjunto próprio do Kodi.',
              'Quando os sons da interface tocam: não durante a reprodução (padrão do Kodi), sempre ou nunca. Com Nunca, as linhas de conjunto e volume ficam esmaecidas.',
              'O quão altos são os sons da interface em relação ao que está tocando.',
              'Este conjunto de sons não está instalado: %s'],
    'pt_pt': ['Sons', 'Conjunto de sons', 'Feltro', 'Gota', 'Marimba', 'Tique', 'Não durante a reprodução',
              'Os sons que o Kodi faz quando se move, prime OK e volta atrás. Na linha aberta, Esquerda / Direita toca cada conjunto; OK mantém-no. Kodi é o conjunto próprio do Kodi.',
              'Quando tocam os sons da interface: não durante a reprodução (predefinição do Kodi), sempre ou nunca. Com Nunca, as linhas do conjunto e do volume ficam esbatidas.',
              'O volume dos sons da interface em relação ao que está a tocar.',
              'Este conjunto de sons não está instalado: %s'],
    'ru_ru': ['Звуки', 'Набор звуков', 'Войлок', 'Капля', 'Маримба', 'Тиканье', 'Не во время воспроизведения',
              'Звуки, которые Kodi издаёт при перемещении, нажатии OK и возврате. В открытой строке Влево / Вправо проигрывает каждый набор; OK оставляет его. Kodi — собственный набор Kodi.',
              'Когда звучат звуки интерфейса: не во время воспроизведения (по умолчанию в Kodi), всегда или никогда. При «Никогда» строки набора и громкости приглушены.',
              'Насколько громко звучат звуки интерфейса относительно воспроизводимого.',
              'Этот набор звуков не установлен: %s'],
    'sv_se': ['Ljud', 'Ljuduppsättning', 'Filt', 'Droppe', 'Marimba', 'Tick', 'Inte under uppspelning',
              'Ljuden Kodi gör när du flyttar dig, trycker OK och går tillbaka. I den öppna raden spelar Vänster / Höger varje uppsättning; OK behåller den. Kodi är Kodis egen uppsättning.',
              'När gränssnittsljuden spelas: inte medan något spelas (Kodis standard), alltid eller aldrig. Med Aldrig är raderna för uppsättning och volym nedtonade.',
              'Hur höga gränssnittsljuden är jämfört med det som spelas.',
              'Den här ljuduppsättningen är inte installerad: %s'],
    'tr_tr': ['Sesler', 'Ses seti', 'Keçe', 'Damla', 'Marimba', 'Tık', 'Oynatma sırasında değil',
              "Kodi'nin gezinirken, OK'a basarken ve geri giderken çıkardığı sesler. Açık satırda Sol / Sağ her seti çalar; OK onu tutar. Kodi, Kodi'nin kendi setidir.",
              'Arayüz seslerinin ne zaman çalacağı: bir şey oynatılırken değil (Kodi varsayılanı), her zaman ya da asla. Asla seçiliyken set ve ses düzeyi satırları soluk görünür.',
              'Arayüz seslerinin oynatılan şeye göre ne kadar yüksek olduğu.',
              'Bu ses seti yüklü değil: %s'],
    'uk_ua': ['Звуки', 'Набір звуків', 'Повсть', 'Крапля', 'Маримба', 'Цокання', 'Не під час відтворення',
              'Звуки, які Kodi видає під час переміщення, натискання OK і повернення. У відкритому рядку Ліворуч / Праворуч відтворює кожен набір; OK залишає його. Kodi — власний набір Kodi.',
              'Коли звучать звуки інтерфейсу: не під час відтворення (типово в Kodi), завжди або ніколи. Із «Ніколи» рядки набору та гучності приглушені.',
              'Наскільки гучні звуки інтерфейсу порівняно з тим, що відтворюється.',
              'Цей набір звуків не встановлено: %s'],
    'zh_cn': ['声音', '声音方案', '毛毡', '水滴', '马林巴', '嘀嗒', '播放时不发声',
              '移动、按确定和返回时 Kodi 发出的声音。在展开的行中按左 / 右试听每套方案，按确定保留。Kodi 为 Kodi 自带的方案。',
              '界面声音何时播放：播放时不发声（Kodi 默认）、始终或从不。选择从不时，方案和音量两行会变暗。',
              '界面声音相对于正在播放内容的音量。',
              '此声音方案未安装：%s'],
    'zh_tw': ['聲音', '聲音配置', '毛氈', '水滴', '馬林巴', '滴答', '播放時不發聲',
              '移動、按確定與返回時 Kodi 發出的聲音。在展開的列中按左 / 右試聽每組配置，按確定保留。Kodi 為 Kodi 內建的配置。',
              '介面聲音何時播放：播放時不發聲（Kodi 預設）、一律或永不。選擇永不時，配置與音量兩列會變暗。',
              '介面聲音相對於正在播放內容的音量。',
              '此聲音配置未安裝：%s'],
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
