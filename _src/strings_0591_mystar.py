# -*- coding: utf-8 -*-
"""0.59.1 strings 32934-32936, all 23 languages: rate the song playing, and your own rating on posters (myrating_0591.py).
Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32934, 32935, 32936]
EN = ['Rate this song', 'My rating on posters',
      'A small star with your own rating, 1 to 10, on the posters of the films and shows you have rated.']
T = {
    'cs_cz': ['Ohodnotit tuto skladbu', 'Moje hodnocení na plakátech',
              'Malá hvězdička s vaším vlastním hodnocením, 1 až 10, na plakátech filmů a seriálů, které jste ohodnotili.'],
    'da_dk': ['Bedøm denne sang', 'Min bedømmelse på plakater',
              'En lille stjerne med din egen bedømmelse, 1 til 10, på plakaterne for de film og serier, du har bedømt.'],
    'de_de': ['Diesen Titel bewerten', 'Meine Bewertung auf Postern',
              'Ein kleiner Stern mit deiner eigenen Bewertung, 1 bis 10, auf den Postern der Filme und Serien, die du bewertet hast.'],
    'el_gr': ['Βαθμολογήστε αυτό το τραγούδι', 'Η βαθμολογία μου στις αφίσες',
              'Ένα μικρό αστέρι με τη δική σας βαθμολογία, 1 έως 10, στις αφίσες των ταινιών και των σειρών που έχετε βαθμολογήσει.'],
    'es_es': ['Puntúa esta canción', 'Mi puntuación en los pósteres',
              'Una pequeña estrella con tu propia puntuación, de 1 a 10, en los pósteres de las películas y series que has puntuado.'],
    'fi_fi': ['Arvioi tämä kappale', 'Oma arvio julisteissa',
              'Pieni tähti, jossa on oma arviosi 1–10, arvioimiesi elokuvien ja sarjojen julisteissa.'],
    'fr_fr': ['Noter ce morceau', 'Ma note sur les affiches',
              'Une petite étoile avec votre propre note, de 1 à 10, sur les affiches des films et séries que vous avez notés.'],
    'hu_hu': ['Dal értékelése', 'Saját értékelés a posztereken',
              'Kis csillag a saját értékeléseddel, 1-től 10-ig, az általad értékelt filmek és sorozatok poszterein.'],
    'it_it': ['Valuta questo brano', 'Il mio voto sulle locandine',
              'Una piccola stella con il tuo voto, da 1 a 10, sulle locandine dei film e delle serie che hai votato.'],
    'ja_jp': ['この曲を評価', 'ポスターに自分の評価',
              '評価した映画や番組のポスターに、自分の評価（1～10）を小さな星で表示します。'],
    'ko_kr': ['이 곡 평가', '포스터에 내 평점',
              '평가한 영화와 TV 프로그램의 포스터에 내 평점(1~10)을 작은 별로 표시합니다.'],
    'nb_no': ['Vurder denne sangen', 'Min vurdering på plakater',
              'En liten stjerne med din egen vurdering, 1 til 10, på plakatene til filmene og seriene du har vurdert.'],
    'nl_nl': ['Beoordeel dit nummer', 'Mijn beoordeling op posters',
              'Een kleine ster met je eigen beoordeling, 1 tot 10, op de posters van de films en series die je hebt beoordeeld.'],
    'pl_pl': ['Oceń ten utwór', 'Moja ocena na plakatach',
              'Mała gwiazdka z Twoją własną oceną, od 1 do 10, na plakatach ocenionych filmów i seriali.'],
    'pt_br': ['Avaliar esta música', 'Minha nota nos pôsteres',
              'Uma pequena estrela com a sua própria nota, de 1 a 10, nos pôsteres dos filmes e séries que você avaliou.'],
    'pt_pt': ['Classificar esta música', 'A minha classificação nos cartazes',
              'Uma pequena estrela com a sua própria classificação, de 1 a 10, nos cartazes dos filmes e séries que classificou.'],
    'ru_ru': ['Оцените эту песню', 'Моя оценка на постерах',
              'Маленькая звезда с вашей собственной оценкой от 1 до 10 на постерах фильмов и сериалов, которые вы оценили.'],
    'sv_se': ['Betygsätt låten', 'Mitt betyg på affischer',
              'En liten stjärna med ditt eget betyg, 1 till 10, på affischerna för de filmer och serier du har betygsatt.'],
    'tr_tr': ['Bu şarkıyı puanla', 'Afişlerde kendi puanım',
              'Puanladığınız film ve dizilerin afişlerinde, 1 ile 10 arası kendi puanınızı gösteren küçük bir yıldız.'],
    'uk_ua': ['Оцініть цю пісню', 'Моя оцінка на постерах',
              'Маленька зірка з вашою власною оцінкою від 1 до 10 на постерах фільмів і серіалів, які ви оцінили.'],
    'zh_cn': ['为这首歌曲评分', '在海报上显示我的评分',
              '在您评过分的电影和剧集的海报上，用小星标显示您自己的评分（1 到 10）。'],
    'zh_tw': ['為這首歌曲評分', '在海報上顯示我的評分',
              '在您評過分的電影和影集的海報上，用小星標顯示您自己的評分（1 到 10）。'],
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
