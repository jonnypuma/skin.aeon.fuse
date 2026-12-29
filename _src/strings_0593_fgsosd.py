# -*- coding: utf-8 -*-
"""0.59.3 strings 32941 (was: no place for disc art) and 32942, all 23 languages: Fusion's player controls, design B
(fgsosd_0591.py): the words in the middle of the button row while the time line has the focus (Left / Right are the
remote's keys, they jump in the film), and the help line of Spinning disc art in Fusion. Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32941, 32942]
EN = ['Left / Right skips', 'Fusion: the disc art turns out of the top of the poster on the player controls, for videos that have it. On unless you choose otherwise.']
T = {
    'cs_cz': ['Vlevo / vpravo přeskakuje', 'Fusion: obrázek disku se točí nad horním okrajem plakátu u ovládání přehrávače, pokud ho video má. Zapnuto, dokud nezvolíte jinak.'],
    'da_dk': ['Venstre / højre spoler', 'Fusion: diskbilledet drejer op af plakatens overkant ved afspillerknapperne, når videoen har et. Slået til, medmindre du vælger andet.'],
    'de_de': ['Links / Rechts springt', 'Fusion: Die Disc-Art dreht sich bei der Player-Steuerung oben aus dem Poster heraus, wenn das Video eine hat. Eingeschaltet, solange du nichts anderes wählst.'],
    'el_gr': ['Αριστερά / δεξιά: άλμα', 'Fusion: η εικόνα του δίσκου γυρίζει πάνω από την αφίσα στα χειριστήρια, για βίντεο που την έχουν. Ενεργό, εκτός αν επιλέξετε κάτι άλλο.'],
    'es_es': ['Izq. / der. salta', 'Fusion: el arte del disco gira asomando por encima del póster en los controles, en los vídeos que lo tienen. Activado si no eliges otra cosa.'],
    'fi_fi': ['Vasen / oikea hyppää', 'Fusion: levykuva pyörii julisteen yläreunasta soittimen ohjaimissa, jos videolla on sellainen. Käytössä, ellet valitse toisin.'],
    'fr_fr': ['Gauche / droite : saut', 'Fusion : l\'image du disque tourne en sortant du haut de l\'affiche dans les commandes, pour les vidéos qui en ont une. Activé sauf si vous choisissez autre chose.'],
    'hu_hu': ['Balra / jobbra ugrik', 'Fusion: a lemezkép a poszter felső széléből kiemelkedve forog a vezérlőknél, ha a videóhoz van. Bekapcsolva, hacsak mást nem választasz.'],
    'it_it': ['Sinistra / destra salta', 'Fusion: l\'immagine del disco gira uscendo dal bordo superiore della locandina nei comandi, per i video che ce l\'hanno. Attiva se non scegli altro.'],
    'ja_jp': ['左 / 右でスキップ', 'Fusion: 再生コントロールで、ディスクアートのある動画ではポスターの上端からディスクが回転して現れます。変更しない限りオンです。'],
    'ko_kr': ['왼쪽 / 오른쪽 건너뛰기', 'Fusion: 디스크 아트가 있는 동영상이면 재생 컨트롤의 포스터 위쪽에서 디스크가 회전합니다. 다르게 선택하지 않으면 켜져 있습니다.'],
    'nb_no': ['Venstre / høyre spoler', 'Fusion: diskbildet roterer opp av plakatens overkant ved avspillerknappene når videoen har et. På med mindre du velger noe annet.'],
    'nl_nl': ['Links / rechts springt', 'Fusion: de disc-art draait bij de afspeelknoppen boven uit de poster, bij video\'s die hem hebben. Aan, tenzij je iets anders kiest.'],
    'pl_pl': ['Lewo / prawo przeskakuje', 'Fusion: grafika płyty obraca się, wystając znad plakatu przy sterowaniu, jeśli film ją ma. Włączone, dopóki nie wybierzesz inaczej.'],
    'pt_br': ['Esquerda / direita pula', 'Fusion: a arte do disco gira saindo do topo do pôster nos controles, nos vídeos que a têm. Ativado, a menos que você escolha outra opção.'],
    'pt_pt': ['Esquerda / direita salta', 'Fusion: a arte do disco roda a sair do topo do póster nos controlos, nos vídeos que a têm. Ativo, a menos que escolha outra opção.'],
    'ru_ru': ['Влево / вправо: переход', 'Fusion: изображение диска вращается над верхним краем постера у кнопок плеера, если оно есть у видео. Включено, пока вы не выберете другое.'],
    'sv_se': ['Vänster / höger spolar', 'Fusion: skivbilden snurrar upp ur affischens överkant vid spelarkontrollerna när videon har en. På om du inte väljer något annat.'],
    'tr_tr': ['Sol / sağ atlar', 'Fusion: videoda varsa disk görseli, oynatıcı düğmelerinde afişin üst kenarından çıkarak döner. Başka bir şey seçmediğiniz sürece açıktır.'],
    'uk_ua': ['Вліво / вправо: перехід', 'Fusion: зображення диска обертається над верхнім краєм постера біля кнопок плеєра, якщо воно є у відео. Увімкнено, доки ви не виберете інше.'],
    'zh_cn': ['左 / 右键跳转', 'Fusion：视频有光盘图时，播放控制中的光盘从海报上缘露出并旋转。默认开启，除非您另行选择。'],
    'zh_tw': ['左 / 右鍵跳轉', 'Fusion：影片有光碟圖時，播放控制中的光碟會從海報上緣露出並旋轉。預設開啟，除非您另行選擇。'],
}


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


langs = sorted(d for d in os.listdir(L) if d.startswith('resource.language.'))
assert len(langs) == 23 and set(T) == {d.split('.')[-1] for d in langs} - {'en_gb'}, set(d.split('.')[-1] for d in langs) ^ set(T)
assert all(len(v) == len(IDS) for v in T.values())
for d in langs:
    code = d.split('.')[-1]
    p = os.path.join(L, d, 'strings.po')
    t = io.open(p, encoding='utf-8').read()
    for i, n in enumerate(IDS):
        t = re.sub(r'\n*msgctxt "#%d"\nmsgid ".*?"\nmsgstr ".*?"(?=\n|$)' % n, '', t)
        t = t.rstrip('\n') + '\n\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (n, esc(EN[i]), '' if code == 'en_gb' else esc(T[code][i]))
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('strings', IDS[0], '-', IDS[-1], 'in', len(langs), 'languages')
