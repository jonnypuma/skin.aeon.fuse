# -*- coding: utf-8 -*-
"""0.57.4 strings 32876-32882, all 23 languages: the What's new card after a skin update (helper whatsnew.py) and its
two Skin settings rows (whatsnew_0574.py). Repeatable."""
import io
import os
import re

L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'language')
IDS = [32876, 32877, 32878, 32879, 32880, 32881, 32882]
EN = ["What's new",
      "What's new in %s",
      'Full changelog',
      "What's new after an update",
      "This skin version's notes, with a button for the full changelog.",
      'Once after the skin updates, a card on Home tells what changed, with a button for the full changelog.',
      'More in the full changelog.']
T = {
    'cs_cz': ['Co je nového', 'Co je nového v %s', 'Celý seznam změn', 'Co je nového po aktualizaci',
              'Poznámky k této verzi vzhledu s tlačítkem pro celý seznam změn.',
              'Jednou po aktualizaci vzhledu ukáže karta na Domů, co se změnilo, s tlačítkem pro celý seznam změn.',
              'Více v celém seznamu změn.'],
    'da_dk': ['Nyheder', 'Nyheder i %s', 'Fuld ændringslog', 'Nyheder efter en opdatering',
              'Noterne til denne skinversion med en knap til den fulde ændringslog.',
              'Én gang efter at skinnet er opdateret, viser et kort på Hjem, hvad der er ændret, med en knap til den fulde ændringslog.',
              'Mere i den fulde ændringslog.'],
    'de_de': ['Neuigkeiten', 'Neu in %s', 'Vollständiges Änderungsprotokoll', 'Neuigkeiten nach einem Update',
              'Die Hinweise zu dieser Skin-Version, mit einer Schaltfläche für das vollständige Änderungsprotokoll.',
              'Einmal nach einem Skin-Update zeigt eine Karte auf der Startseite, was sich geändert hat, mit einer Schaltfläche für das vollständige Änderungsprotokoll.',
              'Mehr im vollständigen Änderungsprotokoll.'],
    'el_gr': ['Τι νέο υπάρχει', 'Τι νέο υπάρχει στο %s', 'Πλήρες αρχείο αλλαγών', 'Τι νέο υπάρχει μετά από ενημέρωση',
              'Οι σημειώσεις αυτής της έκδοσης του skin, με ένα κουμπί για το πλήρες αρχείο αλλαγών.',
              'Μία φορά μετά την ενημέρωση του skin, μια κάρτα στην Αρχική δείχνει τι άλλαξε, με ένα κουμπί για το πλήρες αρχείο αλλαγών.',
              'Περισσότερα στο πλήρες αρχείο αλλαγών.'],
    'es_es': ['Novedades', 'Novedades de %s', 'Registro de cambios completo', 'Novedades tras una actualización',
              'Las notas de esta versión de la skin, con un botón para el registro de cambios completo.',
              'Una vez tras actualizarse la skin, una tarjeta en Inicio cuenta qué ha cambiado, con un botón para el registro de cambios completo.',
              'Más en el registro de cambios completo.'],
    'fi_fi': ['Mitä uutta', 'Mitä uutta: %s', 'Koko muutosloki', 'Mitä uutta päivityksen jälkeen',
              'Tämän ulkoasuversion muistiinpanot ja painike koko muutoslokiin.',
              'Kerran ulkoasun päivityksen jälkeen kortti Kotinäkymässä kertoo, mikä muuttui, ja painike avaa koko muutoslokin.',
              'Lisää koko muutoslokissa.'],
    'fr_fr': ['Nouveautés', 'Nouveautés de %s', 'Journal des modifications complet', 'Nouveautés après une mise à jour',
              'Les notes de cette version du skin, avec un bouton pour le journal des modifications complet.',
              'Une fois après une mise à jour du skin, une carte sur l\'Accueil indique ce qui a changé, avec un bouton pour le journal des modifications complet.',
              'Plus dans le journal des modifications complet.'],
    'hu_hu': ['Újdonságok', 'Újdonságok: %s', 'Teljes változásnapló', 'Újdonságok frissítés után',
              'A felszín ezen verziójának jegyzetei, gombbal a teljes változásnaplóhoz.',
              'A felszín frissítése után egyszer egy kártya a Kezdőlapon megmutatja, mi változott, gombbal a teljes változásnaplóhoz.',
              'Több a teljes változásnaplóban.'],
    'it_it': ['Novità', 'Novità di %s', 'Registro modifiche completo', 'Novità dopo un aggiornamento',
              'Le note di questa versione della skin, con un pulsante per il registro modifiche completo.',
              'Una volta dopo l\'aggiornamento della skin, una scheda nella Home mostra cosa è cambiato, con un pulsante per il registro modifiche completo.',
              'Altro nel registro modifiche completo.'],
    'ja_jp': ['新機能', '%s の新機能', '完全な変更履歴', 'アップデート後に新機能を表示',
              'このスキンバージョンのノートと、完全な変更履歴を開くボタン。',
              'スキンの更新後に一度だけ、ホームのカードに変更点と完全な変更履歴を開くボタンを表示します。',
              '詳しくは完全な変更履歴へ。'],
    'ko_kr': ['새로운 기능', '%s의 새로운 기능', '전체 변경 기록', '업데이트 후 새로운 기능',
              '이 스킨 버전의 노트와 전체 변경 기록 버튼.',
              '스킨이 업데이트된 뒤 한 번, 홈의 카드가 바뀐 점을 알려 주고 전체 변경 기록 버튼을 보여 줍니다.',
              '자세한 내용은 전체 변경 기록에서.'],
    'nb_no': ['Nyheter', 'Nyheter i %s', 'Full endringslogg', 'Nyheter etter en oppdatering',
              'Notatene for denne skinversjonen, med en knapp for full endringslogg.',
              'Én gang etter at skinnet er oppdatert, viser et kort på Hjem hva som er endret, med en knapp for full endringslogg.',
              'Mer i full endringslogg.'],
    'nl_nl': ['Wat is er nieuw', 'Nieuw in %s', 'Volledig wijzigingslogboek', 'Wat is er nieuw na een update',
              'De notities van deze skinversie, met een knop voor het volledige wijzigingslogboek.',
              'Eén keer na een skin-update vertelt een kaart op Home wat er veranderd is, met een knop voor het volledige wijzigingslogboek.',
              'Meer in het volledige wijzigingslogboek.'],
    'pl_pl': ['Co nowego', 'Co nowego w %s', 'Pełny dziennik zmian', 'Co nowego po aktualizacji',
              'Informacje o tej wersji skórki z przyciskiem do pełnego dziennika zmian.',
              'Raz po aktualizacji skórki karta na ekranie głównym pokazuje, co się zmieniło, z przyciskiem do pełnego dziennika zmian.',
              'Więcej w pełnym dzienniku zmian.'],
    'pt_br': ['Novidades', 'Novidades do %s', 'Registro de alterações completo', 'Novidades após uma atualização',
              'As notas desta versão da skin, com um botão para o registro de alterações completo.',
              'Uma vez após a atualização da skin, um cartão no Início mostra o que mudou, com um botão para o registro de alterações completo.',
              'Mais no registro de alterações completo.'],
    'pt_pt': ['Novidades', 'Novidades do %s', 'Registo de alterações completo', 'Novidades após uma atualização',
              'As notas desta versão da skin, com um botão para o registo de alterações completo.',
              'Uma vez após a atualização da skin, um cartão no Início mostra o que mudou, com um botão para o registo de alterações completo.',
              'Mais no registo de alterações completo.'],
    'ru_ru': ['Что нового', 'Что нового в %s', 'Полный список изменений', 'Что нового после обновления',
              'Заметки к этой версии скина с кнопкой для полного списка изменений.',
              'Один раз после обновления скина карточка на главном экране расскажет, что изменилось, с кнопкой для полного списка изменений.',
              'Подробнее в полном списке изменений.'],
    'sv_se': ['Nyheter', 'Nyheter i %s', 'Fullständig ändringslogg', 'Nyheter efter en uppdatering',
              'Anteckningarna för den här skinversionen, med en knapp för den fullständiga ändringsloggen.',
              'En gång efter att skinnet uppdaterats visar ett kort på Hem vad som ändrats, med en knapp för den fullständiga ändringsloggen.',
              'Mer i den fullständiga ändringsloggen.'],
    'tr_tr': ['Yenilikler', '%s sürümündeki yenilikler', 'Tam değişiklik günlüğü', 'Güncellemeden sonra yenilikler',
              'Bu kaplama sürümünün notları ve tam değişiklik günlüğü için bir düğme.',
              'Kaplama güncellendikten sonra bir kez, Ana Sayfa\'daki bir kart nelerin değiştiğini, tam değişiklik günlüğü düğmesiyle birlikte gösterir.',
              'Daha fazlası tam değişiklik günlüğünde.'],
    'uk_ua': ['Що нового', 'Що нового в %s', 'Повний список змін', 'Що нового після оновлення',
              'Нотатки до цієї версії скіна з кнопкою для повного списку змін.',
              'Один раз після оновлення скіна картка на головному екрані розповість, що змінилося, з кнопкою для повного списку змін.',
              'Докладніше в повному списку змін.'],
    'zh_cn': ['新功能', '%s 的新功能', '完整更新日志', '更新后显示新功能',
              '此皮肤版本的说明，并附有打开完整更新日志的按钮。',
              '皮肤更新后，主页上的卡片会显示一次更改内容，并附有打开完整更新日志的按钮。',
              '更多内容见完整更新日志。'],
    'zh_tw': ['新功能', '%s 的新功能', '完整更新記錄', '更新後顯示新功能',
              '此面板版本的說明，並附有開啟完整更新記錄的按鈕。',
              '面板更新後，首頁上的卡片會顯示一次變更內容，並附有開啟完整更新記錄的按鈕。',
              '更多內容見完整更新記錄。'],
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
