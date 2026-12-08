# -*- coding: utf-8 -*-
"""0.57.1 strings 32865-32866, all 23 languages: Choose art's wrong-shape warning (artpick_05660.py, helper
artpickshape.py). Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32865, 32866]
EN = ['Wrong shape', 'Expected']
T = {
    'cs_cz': ['Špatný tvar', 'Očekáváno'],
    'da_dk': ['Forkert form', 'Forventet'],
    'de_de': ['Falsche Form', 'Erwartet'],
    'el_gr': ['Λάθος σχήμα', 'Αναμενόμενο'],
    'es_es': ['Forma incorrecta', 'Esperado'],
    'fi_fi': ['Väärä muoto', 'Odotettu'],
    'fr_fr': ['Mauvais format', 'Attendu'],
    'hu_hu': ['Rossz alak', 'Várt'],
    'it_it': ['Forma errata', 'Previsto'],
    'ja_jp': ['形が違います', '想定'],
    'ko_kr': ['잘못된 비율', '예상'],
    'nb_no': ['Feil form', 'Forventet'],
    'nl_nl': ['Verkeerde vorm', 'Verwacht'],
    'pl_pl': ['Zły kształt', 'Oczekiwano'],
    'pt_br': ['Formato errado', 'Esperado'],
    'pt_pt': ['Formato errado', 'Esperado'],
    'ru_ru': ['Неверная форма', 'Ожидается'],
    'sv_se': ['Fel form', 'Förväntat'],
    'tr_tr': ['Yanlış biçim', 'Beklenen'],
    'uk_ua': ['Неправильна форма', 'Очікується'],
    'zh_cn': ['形状不对', '应为'],
    'zh_tw': ['形狀不對', '應為'],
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
    print('strings 32865-32866 in %d languages' % len(os.listdir(L)))


if __name__ == '__main__':
    main()
