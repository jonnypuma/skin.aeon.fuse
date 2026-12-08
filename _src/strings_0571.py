# -*- coding: utf-8 -*-
"""0.57.1: string 31836 (Lyrics style help) still said Words needs Estuary MOD V2 installed for its fonts; the Words
fonts are bundled in fonts/lyrics since 0.27.5. New text in all 23 languages. Run from the skin folder. Repeatable."""
import io
import os
import re

ID = 31836
EN = 'Lines: the current line between its neighbours. Words: the lyrics animated word by word.'
T = {
    'cs_cz': 'Řádky: aktuální řádek mezi sousedy. Slova: text animovaný slovo po slově.',
    'da_dk': 'Linjer: den aktuelle linje mellem sine naboer. Ord: sangteksten animeret ord for ord.',
    'de_de': 'Zeilen: die aktuelle Zeile zwischen ihren Nachbarn. Wörter: der Liedtext Wort für Wort animiert.',
    'el_gr': 'Γραμμές: η τρέχουσα γραμμή ανάμεσα στις γειτονικές. Λέξεις: οι στίχοι κινούνται λέξη προς λέξη.',
    'es_es': 'Líneas: la línea actual entre sus vecinas. Palabras: la letra animada palabra por palabra.',
    'fi_fi': 'Rivit: nykyinen rivi naapuriensa välissä. Sanat: sanoitukset animoituina sana sanalta.',
    'fr_fr': 'Lignes : la ligne en cours entre ses voisines. Mots : les paroles animées mot par mot.',
    'hu_hu': 'Sorok: az aktuális sor a szomszédai között. Szavak: a dalszöveg szóról szóra animálva.',
    'it_it': 'Righe: la riga corrente tra le vicine. Parole: il testo animato parola per parola.',
    'ja_jp': '行: 現在の行を前後の行の間に表示。単語: 歌詞を一語ずつアニメーション表示。',
    'ko_kr': '줄: 현재 줄을 앞뒤 줄 사이에 표시. 단어: 가사를 단어별로 애니메이션 표시.',
    'nb_no': 'Linjer: gjeldende linje mellom naboene. Ord: sangteksten animert ord for ord.',
    'nl_nl': 'Regels: de huidige regel tussen zijn buren. Woorden: de songtekst woord voor woord geanimeerd.',
    'pl_pl': 'Linie: bieżąca linia między sąsiednimi. Słowa: tekst animowany słowo po słowie.',
    'pt_br': 'Linhas: a linha atual entre as vizinhas. Palavras: a letra animada palavra por palavra.',
    'pt_pt': 'Linhas: a linha atual entre as vizinhas. Palavras: a letra animada palavra a palavra.',
    'ru_ru': 'Строки: текущая строка между соседними. Слова: текст, анимированный слово за словом.',
    'sv_se': 'Rader: den aktuella raden mellan sina grannar. Ord: låttexten animerad ord för ord.',
    'tr_tr': 'Satırlar: geçerli satır komşuları arasında. Kelimeler: sözler kelime kelime canlandırılır.',
    'uk_ua': 'Рядки: поточний рядок між сусідніми. Слова: текст, анімований слово за словом.',
    'zh_cn': '行：当前行位于前后行之间。逐词：歌词逐词动画显示。',
    'zh_tw': '行：目前行位於前後行之間。逐字：歌詞逐字動畫顯示。',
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
