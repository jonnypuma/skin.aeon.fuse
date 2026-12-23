# -*- coding: utf-8 -*-
"""0.59.0 strings 32929-32933, all 23 languages: the rating card after a film or a season (Custom_1181_Rate.xml, helper
ratecard.py) and its Skin settings row (ratecard_0590.py). Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32929, 32930, 32931, 32932, 32933]
EN = ['Rate this film', 'Rate this season', 'Not now', 'Rating card at the end',
      'After a film or the last episode of a season, a small card asks for your own rating, 1 to 10. It goes away by '
      'itself, and titles you have already rated are not asked about.']
T = {
    'cs_cz': ['Ohodnotit tento film', 'Ohodnotit tuto řadu', 'Teď ne', 'Karta hodnocení na konci',
              'Po filmu nebo poslední epizodě řady se malá karta zeptá na vaše vlastní hodnocení, 1 až 10. Sama zmizí a na už ohodnocené tituly se neptá.'],
    'da_dk': ['Bedøm denne film', 'Bedøm denne sæson', 'Ikke nu', 'Bedømmelseskort til sidst',
              'Efter en film eller sæsonens sidste afsnit spørger et lille kort om din egen bedømmelse, 1 til 10. Det forsvinder af sig selv, og titler, du allerede har bedømt, spørges der ikke om.'],
    'de_de': ['Diesen Film bewerten', 'Diese Staffel bewerten', 'Nicht jetzt', 'Bewertungskarte am Ende',
              'Nach einem Film oder der letzten Folge einer Staffel fragt eine kleine Karte nach deiner eigenen Bewertung, 1 bis 10. Sie verschwindet von selbst, und bereits bewertete Titel werden nicht abgefragt.'],
    'el_gr': ['Βαθμολογήστε αυτή την ταινία', 'Βαθμολογήστε αυτή τη σεζόν', 'Όχι τώρα', 'Κάρτα βαθμολογίας στο τέλος',
              'Μετά από μια ταινία ή το τελευταίο επεισόδιο μιας σεζόν, μια μικρή κάρτα ζητά τη δική σας βαθμολογία, 1 έως 10. Φεύγει μόνη της και δεν ρωτά για τίτλους που έχετε ήδη βαθμολογήσει.'],
    'es_es': ['Puntúa esta película', 'Puntúa esta temporada', 'Ahora no', 'Tarjeta de puntuación al final',
              'Tras una película o el último episodio de una temporada, una pequeña tarjeta pide tu propia puntuación, de 1 a 10. Desaparece sola y no pregunta por los títulos que ya has puntuado.'],
    'fi_fi': ['Arvioi tämä elokuva', 'Arvioi tämä kausi', 'Ei nyt', 'Arviokortti lopussa',
              'Elokuvan tai kauden viimeisen jakson jälkeen pieni kortti kysyy omaa arviotasi, 1–10. Se katoaa itsestään, eikä jo arvioimistasi nimikkeistä kysytä.'],
    'fr_fr': ['Noter ce film', 'Noter cette saison', 'Pas maintenant', 'Carte de notation à la fin',
              "Après un film ou le dernier épisode d'une saison, une petite carte demande votre propre note, de 1 à 10. Elle disparaît toute seule et ne demande rien pour les titres déjà notés."],
    'hu_hu': ['Film értékelése', 'Évad értékelése', 'Most nem', 'Értékelőkártya a végén',
              'Film vagy az évad utolsó epizódja után egy kis kártya kéri a saját értékelésedet, 1-től 10-ig. Magától eltűnik, és a már értékelt címekre nem kérdez rá.'],
    'it_it': ['Valuta questo film', 'Valuta questa stagione', 'Non ora', 'Scheda di voto alla fine',
              "Dopo un film o l'ultimo episodio di una stagione, una piccola scheda chiede il tuo voto, da 1 a 10. Scompare da sola e non chiede nulla per i titoli già votati."],
    'ja_jp': ['この映画を評価', 'このシーズンを評価', '今はしない', '終了時の評価カード',
              '映画またはシーズン最終話のあと、小さなカードで自分の評価（1～10）をたずねます。カードは自動的に消え、評価済みの作品についてはたずねません。'],
    'ko_kr': ['이 영화 평가', '이 시즌 평가', '나중에', '끝날 때 평가 카드',
              '영화나 시즌의 마지막 에피소드가 끝나면 작은 카드가 내 평점(1~10)을 묻습니다. 카드는 저절로 사라지며, 이미 평가한 작품은 묻지 않습니다.'],
    'nb_no': ['Vurder denne filmen', 'Vurder denne sesongen', 'Ikke nå', 'Vurderingskort på slutten',
              'Etter en film eller sesongens siste episode spør et lite kort om din egen vurdering, 1 til 10. Det forsvinner av seg selv, og titler du alt har vurdert, blir det ikke spurt om.'],
    'nl_nl': ['Beoordeel deze film', 'Beoordeel dit seizoen', 'Niet nu', 'Beoordelingskaart aan het eind',
              'Na een film of de laatste aflevering van een seizoen vraagt een kleine kaart om je eigen beoordeling, 1 tot 10. De kaart verdwijnt vanzelf en vraagt niet naar titels die je al hebt beoordeeld.'],
    'pl_pl': ['Oceń ten film', 'Oceń ten sezon', 'Nie teraz', 'Karta oceny na końcu',
              'Po filmie lub ostatnim odcinku sezonu mała karta prosi o Twoją własną ocenę, od 1 do 10. Znika sama i nie pyta o tytuły, które już oceniono.'],
    'pt_br': ['Avaliar este filme', 'Avaliar esta temporada', 'Agora não', 'Cartão de avaliação no fim',
              'Depois de um filme ou do último episódio de uma temporada, um pequeno cartão pede a sua própria nota, de 1 a 10. Ele some sozinho e não pergunta sobre títulos já avaliados.'],
    'pt_pt': ['Classificar este filme', 'Classificar esta temporada', 'Agora não', 'Cartão de classificação no fim',
              'Depois de um filme ou do último episódio de uma temporada, um pequeno cartão pede a sua própria classificação, de 1 a 10. Desaparece sozinho e não pergunta por títulos já classificados.'],
    'ru_ru': ['Оцените этот фильм', 'Оцените этот сезон', 'Не сейчас', 'Карточка оценки в конце',
              'После фильма или последней серии сезона небольшая карточка просит вашу собственную оценку от 1 до 10. Она исчезает сама и не спрашивает о том, что вы уже оценили.'],
    'sv_se': ['Betygsätt filmen', 'Betygsätt säsongen', 'Inte nu', 'Betygskort på slutet',
              'Efter en film eller säsongens sista avsnitt frågar ett litet kort efter ditt eget betyg, 1 till 10. Det försvinner av sig självt, och titlar du redan har betygsatt frågas det inte om.'],
    'tr_tr': ['Bu filmi puanla', 'Bu sezonu puanla', 'Şimdi değil', 'Sonda puanlama kartı',
              'Bir filmden veya sezonun son bölümünden sonra küçük bir kart kendi puanınızı sorar, 1 ile 10 arası. Kendiliğinden kaybolur ve zaten puanladığınız yapımları sormaz.'],
    'uk_ua': ['Оцініть цей фільм', 'Оцініть цей сезон', 'Не зараз', 'Картка оцінки наприкінці',
              'Після фільму або останньої серії сезону невелика картка просить вашу власну оцінку від 1 до 10. Вона зникає сама й не питає про те, що ви вже оцінили.'],
    'zh_cn': ['为这部电影评分', '为这一季评分', '以后再说', '结束时的评分卡片',
              '电影或一季的最后一集结束后，会出现一张小卡片，请您打出自己的评分（1 到 10）。卡片会自动消失，已评分的影片不会再询问。'],
    'zh_tw': ['為這部電影評分', '為這一季評分', '以後再說', '結束時的評分卡片',
              '電影或一季的最後一集結束後，會出現一張小卡片，請您給出自己的評分（1 到 10）。卡片會自動消失，已評分的影片不會再詢問。'],
}


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


langs = sorted(d for d in os.listdir(L) if d.startswith('resource.language.'))
assert len(langs) == 23 and set(T) == {d.split('.')[-1] for d in langs} - {'en_gb'}, set(d.split('.')[-1] for d in langs) ^ set(T)
for d in langs:
    code = d.split('.')[-1]
    p = os.path.join(L, d, 'strings.po')
    t = io.open(p, encoding='utf-8').read()
    for i, n in enumerate(IDS):
        t = re.sub(r'\n*msgctxt "#%d"\nmsgid ".*?"\nmsgstr ".*?"(?=\n|$)' % n, '', t)
        t = t.rstrip('\n') + '\n\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (n, esc(EN[i]), '' if code == 'en_gb' else esc(T[code][i]))
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('strings', IDS[0], '-', IDS[-1], 'in', len(langs), 'languages')
