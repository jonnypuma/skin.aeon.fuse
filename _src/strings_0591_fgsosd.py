# -*- coding: utf-8 -*-
"""0.59.1 strings 32937-32940, all 23 languages: Fusion's player controls (fgsosd_0591.py). Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32937, 32938, 32939, 32940]          # 32941 has new words since 0.59.3 (strings_0593_fgsosd.py); 32937 and 32938 are not used any more
EN = ['Cast and file', 'Live figures', 'Plot with the player controls',
      'Fusion: the tag line, the plot, the director and the cast at the left of the player controls: always, while paused or never. They make room while you skip.',
      'Fusion\'s player controls have no place for disc art. This setting works in the other styles.']
T = {
    'cs_cz': ['Obsazení a soubor', 'Živé údaje', 'Děj u ovládání přehrávače',
              'Fusion: slogan, děj, režisér a obsazení vlevo u ovládání přehrávače: vždy, při pozastavení nebo nikdy. Při přeskakování ustoupí.',
              'Ovládání přehrávače ve stylu Fusion nemá místo pro obrázek disku. Nastavení funguje v ostatních stylech.'],
    'da_dk': ['Medvirkende og fil', 'Live-tal', 'Handling ved afspillerknapperne',
              'Fusion: tagline, handling, instruktør og medvirkende til venstre ved afspillerknapperne: altid, på pause eller aldrig. De viger, mens du spoler.',
              'Fusions afspillerknapper har ikke plads til diskbillede. Indstillingen virker i de andre stilarter.'],
    'de_de': ['Besetzung und Datei', 'Live-Werte', 'Handlung bei der Player-Steuerung',
              'Fusion: Slogan, Handlung, Regie und Besetzung links neben der Player-Steuerung: immer, bei Pause oder nie. Beim Springen machen sie Platz.',
              'Die Player-Steuerung von Fusion hat keinen Platz für Disc-Art. Die Einstellung wirkt in den anderen Stilen.'],
    'el_gr': ['Ηθοποιοί και αρχείο', 'Ζωντανά στοιχεία', 'Πλοκή στα χειριστήρια αναπαραγωγής',
              'Fusion: το σλόγκαν, η πλοκή, ο σκηνοθέτης και οι ηθοποιοί στα αριστερά των χειριστηρίων: πάντα, σε παύση ή ποτέ. Κρύβονται όσο μετακινείστε στην ταινία.',
              'Τα χειριστήρια του Fusion δεν έχουν χώρο για εικόνα δίσκου. Η ρύθμιση λειτουργεί στα άλλα στιλ.'],
    'es_es': ['Reparto y archivo', 'Datos en vivo', 'Argumento con los controles',
              'Fusion: el eslogan, el argumento, la dirección y el reparto a la izquierda de los controles: siempre, en pausa o nunca. Se apartan mientras avanzas o retrocedes.',
              'Los controles de Fusion no tienen sitio para el arte del disco. El ajuste funciona en los demás estilos.'],
    'fi_fi': ['Näyttelijät ja tiedosto', 'Reaaliaikaiset tiedot', 'Juoni soittimen ohjaimissa',
              'Fusion: iskulause, juoni, ohjaaja ja näyttelijät ohjainten vasemmalla puolella: aina, tauolla tai ei koskaan. Ne väistyvät kelauksen ajaksi.',
              'Fusionin ohjaimissa ei ole tilaa levykuvalle. Asetus toimii muissa tyyleissä.'],
    'fr_fr': ['Distribution et fichier', 'Valeurs en direct', 'Résumé avec les commandes',
              'Fusion : l\'accroche, le résumé, la réalisation et la distribution à gauche des commandes : toujours, en pause ou jamais. Ils s\'effacent pendant les sauts.',
              'Les commandes de Fusion n\'ont pas de place pour l\'image du disque. Ce réglage fonctionne dans les autres styles.'],
    'hu_hu': ['Szereplők és fájl', 'Élő adatok', 'Cselekmény a vezérlőknél',
              'Fusion: a szlogen, a cselekmény, a rendező és a szereplők a vezérlők bal oldalán: mindig, szünetben vagy soha. Ugráskor helyet adnak a képnek.',
              'A Fusion vezérlőiben nincs hely a lemezképnek. A beállítás a többi stílusban működik.'],
    'it_it': ['Cast e file', 'Valori dal vivo', 'Trama con i comandi',
              'Fusion: lo slogan, la trama, la regia e il cast a sinistra dei comandi: sempre, in pausa o mai. Lasciano spazio mentre salti.',
              'I comandi di Fusion non hanno posto per l\'immagine del disco. L\'impostazione funziona negli altri stili.'],
    'ja_jp': ['出演者とファイル', 'リアルタイム情報', '再生コントロールにあらすじ',
              'Fusion: 再生コントロールの左にキャッチコピー、あらすじ、監督、出演者を表示します（常に、一時停止中、表示しない）。スキップ中は隠れます。',
              'Fusion の再生コントロールにはディスクアートの場所がありません。他のスタイルで有効です。'],
    'ko_kr': ['출연진 및 파일', '실시간 수치', '재생 컨트롤에 줄거리',
              'Fusion: 재생 컨트롤 왼쪽에 태그라인, 줄거리, 감독, 출연진을 표시합니다: 항상, 일시정지 중, 안 함. 건너뛰는 동안에는 숨겨집니다.',
              'Fusion의 재생 컨트롤에는 디스크 아트를 넣을 자리가 없습니다. 다른 스타일에서 작동합니다.'],
    'nb_no': ['Medvirkende og fil', 'Direkte tall', 'Handling ved avspillerknappene',
              'Fusion: slagord, handling, regissør og medvirkende til venstre ved avspillerknappene: alltid, på pause eller aldri. De viker mens du spoler.',
              'Fusions avspillerknapper har ikke plass til platebilde. Innstillingen virker i de andre stilene.'],
    'nl_nl': ['Cast en bestand', 'Live cijfers', 'Plot bij de spelerknoppen',
              'Fusion: de slagzin, het plot, de regisseur en de cast links bij de spelerknoppen: altijd, bij pauze of nooit. Ze maken plaats terwijl je spoelt.',
              'De spelerknoppen van Fusion hebben geen plaats voor disc-art. De instelling werkt in de andere stijlen.'],
    'pl_pl': ['Obsada i plik', 'Dane na żywo', 'Fabuła przy sterowaniu',
              'Fusion: slogan, fabuła, reżyser i obsada po lewej stronie sterowania: zawsze, podczas pauzy lub nigdy. Znikają podczas przewijania.',
              'Sterowanie w stylu Fusion nie ma miejsca na obraz płyty. Ustawienie działa w pozostałych stylach.'],
    'pt_br': ['Elenco e arquivo', 'Dados ao vivo', 'Sinopse com os controles',
              'Fusion: o slogan, a sinopse, a direção e o elenco à esquerda dos controles: sempre, em pausa ou nunca. Eles dão espaço enquanto você avança ou volta.',
              'Os controles do Fusion não têm lugar para a arte do disco. O ajuste funciona nos outros estilos.'],
    'pt_pt': ['Elenco e ficheiro', 'Dados em direto', 'Sinopse com os controlos',
              'Fusion: o slogan, a sinopse, a realização e o elenco à esquerda dos controlos: sempre, em pausa ou nunca. Dão espaço enquanto avança ou recua.',
              'Os controlos do Fusion não têm lugar para a arte do disco. A definição funciona nos outros estilos.'],
    'ru_ru': ['Актёры и файл', 'Данные вживую', 'Сюжет рядом с управлением',
              'Fusion: слоган, сюжет, режиссёр и актёры слева от кнопок плеера: всегда, на паузе или никогда. При перемотке они уступают место.',
              'В управлении плеером Fusion нет места для изображения диска. Настройка работает в других стилях.'],
    'sv_se': ['Skådespelare och fil', 'Livesiffror', 'Handling vid spelarknapparna',
              'Fusion: slogan, handling, regissör och skådespelare till vänster vid spelarknapparna: alltid, i pausläge eller aldrig. De ger plats medan du spolar.',
              'Fusions spelarknappar har ingen plats för skivbild. Inställningen fungerar i de andra stilarna.'],
    'tr_tr': ['Oyuncular ve dosya', 'Canlı değerler', 'Oynatıcı düğmelerinde konu',
              'Fusion: slogan, konu, yönetmen ve oyuncular oynatıcı düğmelerinin solunda: her zaman, duraklatınca veya asla. Atlarken yer açarlar.',
              'Fusion oynatıcı düğmelerinde disk görseli için yer yok. Bu ayar diğer stillerde çalışır.'],
    'uk_ua': ['Актори та файл', 'Дані наживо', 'Сюжет біля керування',
              'Fusion: слоган, сюжет, режисер і актори ліворуч від кнопок плеєра: завжди, на паузі або ніколи. Під час перемотування вони поступаються місцем.',
              'У керуванні плеєром Fusion немає місця для зображення диска. Налаштування працює в інших стилях.'],
    'zh_cn': ['演员和文件', '实时数据', '播放控制旁的剧情',
              'Fusion：在播放控制左侧显示标语、剧情、导演和演员：始终、暂停时或从不。跳转时会让出位置。',
              'Fusion 的播放控制没有光盘图的位置。此设置在其他样式中有效。'],
    'zh_tw': ['演員與檔案', '即時數據', '播放控制旁的劇情',
              'Fusion：在播放控制左側顯示標語、劇情、導演和演員：一律、暫停時或永不。跳轉時會讓出位置。',
              'Fusion 的播放控制沒有光碟圖的位置。此設定在其他樣式中有效。'],
}


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


langs = sorted(d for d in os.listdir(L) if d.startswith('resource.language.'))
assert len(langs) == 23 and set(T) == {d.split('.')[-1] for d in langs} - {'en_gb'}, set(d.split('.')[-1] for d in langs) ^ set(T)
assert all(len(v) == len(IDS) + 1 for v in T.values())
for d in langs:
    code = d.split('.')[-1]
    p = os.path.join(L, d, 'strings.po')
    t = io.open(p, encoding='utf-8').read()
    for i, n in enumerate(IDS):
        t = re.sub(r'\n*msgctxt "#%d"\nmsgid ".*?"\nmsgstr ".*?"(?=\n|$)' % n, '', t)
        t = t.rstrip('\n') + '\n\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (n, esc(EN[i]), '' if code == 'en_gb' else esc(T[code][i]))
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('strings', IDS[0], '-', IDS[-1], 'in', len(langs), 'languages')
