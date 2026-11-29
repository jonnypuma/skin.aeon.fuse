# -*- coding: utf-8 -*-
"""0.56.57 Player process info: the heading said "Playing on this Shield" on every box (string 31215, all languages).
It now reads "Playing on this device". Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
NEW = {
    'cs_cz': 'Hraje na tomto zařízení', 'da_dk': 'Afspilles på denne enhed', 'de_de': 'Läuft auf diesem Gerät',
    'el_gr': 'Αναπαράγεται σε αυτή τη συσκευή', 'en_gb': '', 'es_es': 'Reproduciendo en este dispositivo',
    'fi_fi': 'Toistetaan tällä laitteella', 'fr_fr': 'Lecture sur cet appareil', 'hu_hu': 'Lejátszás ezen az eszközön',
    'it_it': 'In riproduzione su questo dispositivo', 'ja_jp': 'このデバイスで再生中', 'ko_kr': '이 기기에서 재생 중',
    'nb_no': 'Spilles på denne enheten', 'nl_nl': 'Speelt op dit apparaat', 'pl_pl': 'Odtwarzane na tym urządzeniu',
    'pt_br': 'Tocando neste dispositivo', 'pt_pt': 'A reproduzir neste dispositivo', 'ru_ru': 'Играет на этом устройстве',
    'sv_se': 'Spelas på den här enheten', 'tr_tr': 'Bu cihazda oynatılıyor', 'uk_ua': 'Грає на цьому пристрої',
    'zh_cn': '正在这台设备上播放', 'zh_tw': '正在這台裝置上播放'}
PAT = re.compile(r'(msgctxt "#31215"\nmsgid ")[^"]*("\nmsgstr ")[^"]*(")')


def main():
    for lang, text in NEW.items():
        p = os.path.join(L, 'resource.language.' + lang, 'strings.po')
        s = io.open(p, encoding='utf-8').read()
        t = PAT.sub(lambda m: m.group(1) + 'Playing on this device' + m.group(2) + text + m.group(3), s)
        if PAT.search(s) is None:
            raise SystemExit('devicename: no 31215 in ' + lang)
        if t != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
            print('devicename:', lang)


if __name__ == '__main__':
    main()
