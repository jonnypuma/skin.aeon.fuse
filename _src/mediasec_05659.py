# -*- coding: utf-8 -*-
"""0.56.59 mediasec: the media facts listed by Video / Audio (the user, 2026-11-17: "All this information should be
shown in the item information page, listed by video and audio categories ... Also show on the second OSD
information page by video and audio category"; 2026-11-28: "yes").

1. Information page (Aeon, Aeon Glass, Fused Glass: VidInfo_PageClassic): a new row "In this file" under the story /
   Ending-at cards, the first stop of Down (before the cast), 396 high like every row of the page; the rows under it
   move one step (420) down and the page slides one step more for each. Three columns: VIDEO (resolution, codec,
   dynamic range, bit depth, frame rate, aspect ratio, source, bitrate), AUDIO (main track, tracks, the other tracks,
   commentary), SUBTITLES / FILE (subtitles, languages, container, size, chapters, version). Kodi's stream details
   where Kodi has them, the media info sidecar for the rest (only while it belongs to this item). A row without a
   value drops out. Only films, episodes and music videos with stream details get the row; the page is unchanged
   otherwise.
2. Player information page 2 (Fused Glass looks, FG_FullInfoPage2_Classic): the Video / Audio / Subtitles lines
   become the same lists in two columns (VIDEO | AUDIO + SUBTITLES); File / Size / Playing on stay under them.
New strings 32824-32831 in all languages. Repeatable."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', '1080i')
LANG = os.path.join(HERE, '..', 'language')
VI = os.path.join(D, 'Includes_VideoInfo.xml')
FP = os.path.join(D, 'Includes_FusedPlayer.xml')
MARK = '0.56.59 mediasec'

# ------------------------------------------------------------------ strings
NEW = [(32832, 'Down for the file details'), (32824, 'Codec'), (32825, 'Frame rate'), (32826, 'Bit depth'), (32827, 'Bitrate'), (32828, 'Tracks'),
       (32829, 'Languages'), (32830, 'Container'), (32831, 'Main track')]
TR = {
    'cs_cz': ['Dolů pro podrobnosti o souboru', 'Kodek', 'Snímková frekvence', 'Bitová hloubka', 'Datový tok', 'Stopy', 'Jazyky', 'Kontejner', 'Hlavní stopa'],
    'da_dk': ['Ned for filens detaljer', 'Codec', 'Billedfrekvens', 'Bitdybde', 'Bithastighed', 'Spor', 'Sprog', 'Container', 'Hovedspor'],
    'de_de': ['Nach unten für die Dateidetails', 'Codec', 'Bildrate', 'Farbtiefe', 'Bitrate', 'Spuren', 'Sprachen', 'Container', 'Hauptspur'],
    'el_gr': ['Κάτω για τα στοιχεία του αρχείου', 'Κωδικοποιητής', 'Ρυθμός καρέ', 'Βάθος bit', 'Ρυθμός bit', 'Κομμάτια', 'Γλώσσες', 'Περιέκτης', 'Κύριο κομμάτι'],
    'es_es': ['Abajo para los detalles del archivo', 'Códec', 'Velocidad de fotogramas', 'Profundidad de bits', 'Tasa de bits', 'Pistas', 'Idiomas', 'Contenedor', 'Pista principal'],
    'fi_fi': ['Alas tiedoston tietoihin', 'Koodekki', 'Kuvataajuus', 'Bittisyvyys', 'Bittinopeus', 'Raidat', 'Kielet', 'Säiliö', 'Pääraita'],
    'fr_fr': ['Bas pour les détails du fichier', 'Codec', "Fréquence d'images", 'Profondeur de bits', 'Débit', 'Pistes', 'Langues', 'Conteneur', 'Piste principale'],
    'hu_hu': ['Le a fájl részleteiért', 'Kodek', 'Képkockasebesség', 'Bitmélység', 'Bitráta', 'Sávok', 'Nyelvek', 'Konténer', 'Fő sáv'],
    'it_it': ['Giù per i dettagli del file', 'Codec', 'Frequenza fotogrammi', 'Profondità di bit', 'Bitrate', 'Tracce', 'Lingue', 'Contenitore', 'Traccia principale'],
    'ja_jp': ['下でファイルの詳細', 'コーデック', 'フレームレート', 'ビット深度', 'ビットレート', 'トラック', '言語', 'コンテナ', 'メイントラック'],
    'ko_kr': ['아래로 파일 세부 정보', '코덱', '프레임 속도', '비트 심도', '비트레이트', '트랙', '언어', '컨테이너', '주 트랙'],
    'nb_no': ['Ned for fildetaljer', 'Kodek', 'Bildefrekvens', 'Bitdybde', 'Bithastighet', 'Spor', 'Språk', 'Container', 'Hovedspor'],
    'nl_nl': ['Omlaag voor de bestandsdetails', 'Codec', 'Beeldsnelheid', 'Bitdiepte', 'Bitrate', 'Sporen', 'Talen', 'Container', 'Hoofdspoor'],
    'pl_pl': ['W dół: szczegóły pliku', 'Kodek', 'Liczba klatek', 'Głębia bitowa', 'Przepływność', 'Ścieżki', 'Języki', 'Kontener', 'Główna ścieżka'],
    'pt_br': ['Para baixo para os detalhes do arquivo', 'Codec', 'Taxa de quadros', 'Profundidade de bits', 'Taxa de bits', 'Faixas', 'Idiomas', 'Contêiner', 'Faixa principal'],
    'pt_pt': ['Para baixo para os detalhes do ficheiro', 'Codec', 'Taxa de fotogramas', 'Profundidade de bits', 'Taxa de bits', 'Faixas', 'Idiomas', 'Contentor', 'Faixa principal'],
    'ru_ru': ['Вниз — сведения о файле', 'Кодек', 'Частота кадров', 'Глубина цвета', 'Битрейт', 'Дорожки', 'Языки', 'Контейнер', 'Основная дорожка'],
    'sv_se': ['Ned för fildetaljer', 'Kodek', 'Bildfrekvens', 'Bitdjup', 'Bithastighet', 'Spår', 'Språk', 'Container', 'Huvudspår'],
    'tr_tr': ['Dosya ayrıntıları için aşağı', 'Kodek', 'Kare hızı', 'Bit derinliği', 'Bit hızı', 'Parçalar', 'Diller', 'Kapsayıcı', 'Ana parça'],
    'uk_ua': ['Вниз — відомості про файл', 'Кодек', 'Частота кадрів', 'Глибина кольору', 'Бітрейт', 'Доріжки', 'Мови', 'Контейнер', 'Основна доріжка'],
    'zh_cn': ['向下查看文件详情', '编解码器', '帧率', '位深', '码率', '音轨', '语言', '容器', '主音轨'],
    'zh_tw': ['向下查看檔案詳情', '編解碼器', '影格率', '位元深度', '位元率', '音軌', '語言', '容器', '主音軌']}


def strings():
    for d in sorted(os.listdir(LANG)):
        code = d.replace('resource.language.', '')
        p = os.path.join(LANG, d, 'strings.po')
        s = io.open(p, encoding='utf-8').read()
        tr = TR.get(code)
        add = ''.join('\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (sid, en, '' if not tr else tr[i])
                      for i, (sid, en) in enumerate(NEW) if '"#%d"' % sid not in s)
        if not add:
            continue
        io.open(p, 'w', encoding='utf-8', newline='').write(s.rstrip('\n') + '\n' + add)


def A(n):
    return '$ADDON[skin.aeon.fuse %d]' % n


# ------------------------------------------------------------------ the facts
GL = 'Skin.HasSetting(aeon.mi.sidecar) + String.IsEqual(Window(Home).Property(aeon.mi.path),ListItem.FileNameAndPath)'
GP = 'String.IsEqual(Window(Home).Property(aeon.pf.mi.path),Player.FilenameAndPath)'


def facts(kind):
    """[(column caption, [(key, value, visible, lines)])]; lines > 1 = a textbox that many lines tall"""
    if kind == 'lib':
        mi = lambda k: 'Window(Home).Property(aeon.mi.%s)' % k  # noqa: E731
        g = GL
        res, codec = '$VAR[Aeon_LVRes]', '[UPPERCASE]$INFO[ListItem.VideoCodec][/UPPERCASE]'
        hdr = '$VAR[Aeon_LVHdr]$INFO[Window(Home).Property(aeon.dvp),  ·  ,]'
        asp = '$VAR[Aeon_LVAsp]'
        aud_k = '$VAR[Aeon_LVAud]$VAR[Aeon_LVCh, ,]$INFO[ListItem.AudioLanguage,  ·  ,]'
        has_v, has_a = '!String.IsEmpty(ListItem.VideoResolution)', '!String.IsEmpty(ListItem.AudioCodec)'
        subs_k, has_s = '$INFO[ListItem.SubtitleLanguage]', '!String.IsEmpty(ListItem.SubtitleLanguage)'
        has_c, has_hdr = '!String.IsEmpty(ListItem.VideoCodec)', '!String.IsEmpty(ListItem.VideoResolution)'
        has_asp = '!String.IsEmpty(ListItem.VideoAspect)'
    else:
        mi = lambda k: 'Window(Home).Property(aeon.pf.mi.%s)' % k  # noqa: E731
        g = GP
        res, codec = '$VAR[OSD_FlagResolution]', '$VAR[OSD_FlagVideoCodec]'
        hdr = '$VAR[FG_ChipHDR]$INFO[Window(Home).Property(aeon.pf.dvp),  ·  ,]'
        asp = '$INFO[VideoPlayer.VideoAspect,,:1]'
        aud_k = '$VAR[OSD_FlagAudio]$INFO[VideoPlayer.AudioLanguage,  ·  ,]'
        has_v, has_a = 'Player.HasVideo', '!String.IsEmpty(VideoPlayer.AudioCodec)'
        subs_k, has_s = '$INFO[Window(Home).Property(aeon.pf.subcount),,  ·  ]$INFO[Window(Home).Property(aeon.pf.subs)]', \
            '!String.IsEmpty(Window(Home).Property(aeon.pf.subs))'
        has_c, has_hdr, has_asp = '!String.IsEmpty(VideoPlayer.VideoCodec)', 'Player.HasVideo', '!String.IsEmpty(VideoPlayer.VideoAspect)'

    def side(k, fmt=None):
        return (fmt or '$INFO[%s]') % mi(k), '%s + !String.IsEmpty(%s)' % (g, mi(k))
    video = [(A(32647), res, has_v, 1), (A(32824), codec, has_c, 1), (A(32370), hdr, has_hdr, 1),
             (A(32826),) + side('bitdepth') + (1,), (A(32825),) + side('fps') + (1,), (A(32648), asp, has_asp, 1),
             (A(32367), '$INFO[%s]$INFO[%s,  ·  ,]' % (mi('format'), mi('vsource')), '%s + !String.IsEmpty(%s)' % (g, mi('format')), 1),
             (A(32827),) + side('bitrate') + (1,)]
    audio = [(A(32831), '$INFO[%s]' % mi('audio'), '%s + !String.IsEmpty(%s)' % (g, mi('audio')), 1),
             (A(32831), aud_k, '%s + ![%s + !String.IsEmpty(%s)]' % (has_a, g, mi('audio')), 1),
             (A(32828),) + side('audio.count') + (1,),
             ('', '$INFO[%s]' % mi('audio.list'), '%s + Integer.IsGreater(%s,1)' % (g, mi('audio.count')), 5),
             (A(32617),) + side('commentary') + (1,)]
    sub_file = [('$LOCALIZE[287]', '$INFO[%s]$INFO[%s,  ·  ,]' % (mi('subs.count'), mi('sdh')), '%s + !String.IsEmpty(%s)' % (g, mi('subs.count')), 1),
                ('$LOCALIZE[287]', subs_k, '%s + ![%s + !String.IsEmpty(%s)]' % (has_s, g, mi('subs.count')), 1),
                (A(32829),) + side('subs.langs') + (2,),
                (A(32830),) + side('container') + (1,), (A(32483),) + side('size') + (1,),
                (A(32618),) + side('chapters') + (1,), (A(31150),) + side('edition') + (1,)]
    return [('$LOCALIZE[291]', video), ('$LOCALIZE[292]', audio), ('$LOCALIZE[287] · %s' % A(32482), sub_file)]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def column(x, y, w, h, caption, rows, st):
    """caption over key / value rows in a grouplist (empty rows drop out)"""
    rh, kw = st['rh'], st['kw']
    o = ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>30</height><aligny>center</aligny><font>%s</font>'
         '<textcolor>%s</textcolor><label>[UPPERCASE]%s[/UPPERCASE]</label></control>' % (x, y, w, st['cap_font'], st['cap'], caption))
    items = ''
    for key, val, cond, lines in rows:
        if lines == 1:
            body = ('<control type="label"><left>0</left><top>0</top><width>%d</width><height>%d</height><aligny>center</aligny><font>%s</font>'
                    '<textcolor>%s</textcolor><label>%s</label></control>'
                    '<control type="label"><left>%d</left><top>0</top><width>%d</width><height>%d</height><aligny>center</aligny><font>%s</font>'
                    '<textcolor>%s</textcolor><label>%s</label></control>'
                    % (kw - 12, rh, st['key_font'], st['key'], key, kw, w - kw, rh, st['val_font'], st['val'], val))
            hh = rh
        else:
            hh = lines * st['line'] + 10
            body = ('<control type="textbox"><left>%d</left><top>5</top><width>%d</width><height>%d</height><font>%s</font>'
                    '<textcolor>%s</textcolor><autoscroll time="2500" delay="5000" repeat="5000">true</autoscroll><label>%s</label></control>'
                    % (kw, w - kw, lines * st['line'], st['val_font'], st['val2'], val))
            if key:
                body = ('<control type="label"><left>0</left><top>0</top><width>%d</width><height>%d</height><aligny>center</aligny>'
                        '<font>%s</font><textcolor>%s</textcolor><label>%s</label></control>' % (kw - 12, rh, st['key_font'], st['key'], key)) + body
        items += '<control type="group"><width>%d</width><height>%d</height><visible>%s</visible>%s</control>' % (w, hh, esc(cond), body)
    o += ('<control type="grouplist"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><itemgap>0</itemgap>'
          '<orientation>vertical</orientation><usecontrolcoords>true</usecontrolcoords>%s</control>' % (x, y + 36, w, h - 36, items))
    return o


LIB_ST = dict(rh=34, kw=170, line=24, cap_font='lb_small_20_bold', cap='$VAR[AG_Accent]', key_font='lb_small_20_semibold',
              key='$VAR[AG_Ink3]', val_font='lb_small_20', val='$VAR[AG_Ink]', val2='$VAR[AG_Ink2]')
PLAY_ST = dict(rh=34, kw=150, line=24, cap_font='pl_cap_16', cap='99ffffff', key_font='pl_small_20_semibold', key='8cffffff',
               val_font='pl_small_20', val='ebffffff', val2='b3ffffff')

# ------------------------------------------------------------------ 1. the information page row
HAS = ('[String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,episode) | String.IsEqual(ListItem.DBType,musicvideo)]'
       ' + !String.IsEmpty(ListItem.VideoResolution)')
FOCUS = 9309


def media_row():
    cols = facts('lib')
    inner = ''
    for i, (cap, rows) in enumerate(cols):
        inner += column(40 + i * 556, 70, 520, 316, cap, rows, LIB_ST)
    return ('\t<!-- %s: the "In this file" row, the first stop of Down -->\n\t<include name="VidInfo_MediaRow">\n'
            '\t\t<control type="group"><left>page_margin</left><top>1060</top><width>1700</width><height>396</height>'
            '<visible>$EXP[VidInfo_HasMedia]</visible><include>AG_Card</include>'
            '<control type="image"><left>0</left><top>0</top><width>6</width><height>396</height><texture colordiffuse="$VAR[AG_Accent]">common/white.png</texture>'
            '<visible>Control.HasFocus(%d)</visible></control>'
            '<control type="label"><left>40</left><top>26</top><width>900</width><height>36</height><font>lb_serif_28</font>'
            '<textcolor>$VAR[AG_Ink]</textcolor><label>%s</label></control>'
            '<control type="label"><left>900</left><top>28</top><width>760</width><height>32</height><align>right</align>'
            '<font>lb_small_20_semibold</font><textcolor>$VAR[AG_Ink2]</textcolor><label>$INFO[Window(Home).Property(aeon.mi.from)]</label>'
            '<visible>%s</visible></control>%s'
            '<control type="button" id="%d"><left>0</left><top>0</top><width>1</width><height>1</height><texturefocus/><texturenofocus/>'
            '<onup condition="Control.IsVisible(9001)">9001</onup><onup condition="!Control.IsVisible(9001)">9000</onup>'
            '<ondown condition="Integer.IsGreater(Container(50).NumItems,0)">50</ondown>'
            '<ondown condition="!Integer.IsGreater(Container(50).NumItems,0) + Integer.IsGreater(Container(9301).NumItems,0)">9301</ondown>'
            '<ondown condition="!Integer.IsGreater(Container(50).NumItems,0) + !Integer.IsGreater(Container(9301).NumItems,0) + Integer.IsGreater(Container(9302).NumItems,0)">9302</ondown>'
            '<onleft>noop</onleft><onright>noop</onright><onclick>noop</onclick></control>'
            '</control>\n\t</include>\n\t<expression name="VidInfo_HasMedia">%s</expression>\n'
            % (MARK, FOCUS, A(32481), esc(GL), inner, FOCUS, esc(HAS)))


def patch_info():
    s = io.open(VI, encoding='utf-8').read()
    if MARK in s:
        return 'info: already'
    a = s.index('\t<include name="VidInfo_PageClassic">')
    s = s[:a] + media_row() + s[a:]
    a = s.index('\t<include name="VidInfo_PageClassic">')
    b = s.index('\n\t</include>', a)
    page = s[a:b]
    # the page slides: one more step for every row when the media row is there
    steps = [(50, 440), (9301, 860), (9302, 1280), (9303, 1700)]
    for cid, off in steps:
        for rm in ('!Skin.HasSetting(aeon.reducemotion)', 'Skin.HasSetting(aeon.reducemotion)'):
            old = 'condition="Control.HasFocus(%d) + %s"' % (cid, rm)
            assert page.count(old) == 1, old
            page = page.replace(old, 'condition="Control.HasFocus(%d) + %s + !$EXP[VidInfo_HasMedia]"' % (cid, rm))
    extra = ''
    for cid, off in [(FOCUS, 440)] + [(c, o + 420) for c, o in steps]:
        extra += ('<animation type="Conditional" condition="Control.HasFocus(%d) + !Skin.HasSetting(aeon.reducemotion) + $EXP[VidInfo_HasMedia]" reversible="true">'
                  '<effect type="slide" start="0,0" end="0,-%d" time="340" tween="sine" easing="inout"/></animation>'
                  '<animation type="Conditional" condition="Control.HasFocus(%d) + Skin.HasSetting(aeon.reducemotion) + $EXP[VidInfo_HasMedia]" reversible="true">'
                  '<effect type="slide" start="0,0" end="0,-%d" time="0"/></animation>' % (cid, off, cid, off))
    anchor = '\t\t\t<include>VidInfo_Hero</include>'
    assert page.count(anchor) == 1
    page = page.replace(anchor, '\t\t\t<!-- %s -->%s\n%s' % (MARK, extra, anchor))
    old = '\t\t\t<include>VidInfo_CastRow</include>\n\t\t\t<include>VidInfo_OnlineRows</include>'
    assert page.count(old) == 1
    page = page.replace(old, '\t\t\t<include>VidInfo_MediaRow</include>\n\t\t\t<control type="group"><!-- %s: one step down under the media row -->'
                             '<animation effect="slide" end="0,420" time="0" condition="$EXP[VidInfo_HasMedia]">Conditional</animation>\n'
                             '\t\t\t<include>VidInfo_CastRow</include>\n\t\t\t<include>VidInfo_OnlineRows</include>\n\t\t\t</control>' % MARK)
    # the header hides while a lower row has focus
    page = page.replace('![Control.HasFocus(50) | Control.HasFocus(9301)', '![Control.HasFocus(%d) | Control.HasFocus(50) | Control.HasFocus(9301)' % FOCUS)
    s = s[:a] + page + s[b:]
    # Down from the buttons: the media row first; Up from the cast: the media row
    n_down = s.count('<param name="down2">50</param>')
    s = s.replace('<param name="down2">50</param>', '<param name="down2">50</param><!-- %s -->' % MARK)
    old = ('<ondown condition="!Control.IsVisible($PARAM[down1]) + Control.IsVisible($PARAM[down2])">$PARAM[down2]</ondown>')
    assert s.count(old) == 1
    s = s.replace(old, '<ondown condition="!Control.IsVisible($PARAM[down1]) + Control.IsVisible(%d)">%d</ondown><!-- %s -->\n\t\t\t'
                       '<ondown condition="!Control.IsVisible($PARAM[down1]) + !Control.IsVisible(%d) + Control.IsVisible($PARAM[down2])">$PARAM[down2]</ondown>'
                  % (FOCUS, FOCUS, MARK, FOCUS))
    for o_ in ('<onup condition="Control.IsVisible(9001)">9001</onup>\n\t\t\t\t<onup condition="!Control.IsVisible(9001)">9000</onup>',):
        i = s.index('<include name="VidInfo_CastRow">')
        j = s.index(o_, i)
        s = s[:j] + ('<onup condition="Control.IsVisible(%d)">%d</onup>\n\t\t\t\t<onup condition="!Control.IsVisible(%d) + Control.IsVisible(9001)">9001</onup>\n'
                     '\t\t\t\t<onup condition="!Control.IsVisible(%d) + !Control.IsVisible(9001)">9000</onup>' % (FOCUS, FOCUS, FOCUS, FOCUS)) + s[j + len(o_):]
    # "Down for ..." names the media row first
    v = '<variable name="VidInfo_NextSection">'
    assert s.count(v) == 1
    s = s.replace(v, v + '<value condition="$EXP[VidInfo_HasMedia] + ![Control.HasFocus(%d) | Control.HasFocus(50) | Control.HasFocus(9301) | '
                         'Control.HasFocus(9302) | Control.HasFocus(9303)]">%s</value>' % (FOCUS, A(32481)))
    io.open(VI, 'w', encoding='utf-8', newline='').write(s)
    return 'info: patched (%d button navs)' % n_down


# ------------------------------------------------------------------ 2. the player's second page
def patch_player():
    s = io.open(FP, encoding='utf-8').read()
    if MARK in s:
        return 'player: already'
    a = s.index('<include name="FG_FullInfoPage2_Classic">')
    b = s.index('\n\t</include>', a)
    page = s[a:b]
    # today's Video / Audio / Subtitles lines (label + textbox each, at 330 / 378 / 426)
    i = page.index('<control type="label"><left>136</left><top>330</top>')
    j = page.index('<control type="label"><left>136</left><top>570</top>')
    cols = facts('play')
    new = '<!-- %s: Video | Audio + Subtitles, the lists -->' % MARK
    new += column(136, 326, 480, 380, cols[0][0], cols[0][1], PLAY_ST)
    new += column(656, 326, 480, 270, cols[1][0], cols[1][1], PLAY_ST)
    subs = [r for r in cols[2][1] if r[0] in ('$LOCALIZE[287]', A(32829))]
    new += column(656, 600, 480, 140, '$LOCALIZE[287]', subs, PLAY_ST)
    page = page[:i] + new + page[j:]
    # File / Size / Playing on move under the lists
    for t0, t1 in ((570, 750), (650, 830), (698, 878)):
        page = page.replace('<left>136</left><top>%d</top>' % t0, '<left>136</left><top>%d</top>' % t1)
        page = page.replace('<left>300</left><top>%d</top>' % t0, '<left>300</left><top>%d</top>' % t1)
    s = s[:a] + page + s[b:]
    io.open(FP, 'w', encoding='utf-8', newline='').write(s)
    return 'player: patched'


def patch_story():
    """Down from the story card (9001) reaches the media row before the cast"""
    s = io.open(VI, encoding='utf-8').read()
    nl = '\n' + '\t' * 5
    old = '<onup>9000</onup>' + nl + '<ondown condition="Integer.IsGreater(Container(50).NumItems,0)">50</ondown>'
    if old not in s:
        return 'story: already'
    assert s.count(old) == 1
    s = s.replace(old, '<onup>9000</onup>' + nl + '<ondown condition="Control.IsVisible(%d)">%d</ondown><!-- %s -->' % (FOCUS, FOCUS, MARK)
                  + nl + '<ondown condition="!Control.IsVisible(%d) + Integer.IsGreater(Container(50).NumItems,0)">50</ondown>' % FOCUS)
    io.open(VI, 'w', encoding='utf-8', newline='').write(s)
    return 'story: patched'


# ------------------------------------------------------------------ 3. Fusion's information page (VidInfo_PageFGS)
# The Cast screen's one-line strip (Video | Audio | Subtitles | Duration, page y 1344-1415) becomes four framed rows of
# 48: VIDEO / AUDIO / SUBTITLES / FILE, each its caption and every fact of that kind on one line (the sidecar's while
# it belongs to this item). It ends at 1536, above the Recommended chevron.
def mi_(k):
    return 'Window(Home).Property(aeon.mi.%s)' % k


FGS_LINES = [
    ('$LOCALIZE[291]', 'MS_FGSVideo',
     '$VAR[VidInfo_FlagRes]$VAR[VidInfo_FlagVideo,  ·  ,]$VAR[VidInfo_FlagHDR,  ·  ,]$INFO[Window(Home).Property(aeon.dvp),  ·  ,]',
     '$INFO[%s,  ·  ,]$INFO[%s,  ·  ,]' % (mi_('bitdepth'), mi_('fps')),
     '$INFO[ListItem.VideoAspect,  ·  ,:1]', '$INFO[%s,  ·  ,]$INFO[%s,  ·  ,]' % (mi_('format'), mi_('bitrate'))),
    ('$LOCALIZE[292]', 'MS_FGSAudio',
     '', '$INFO[%s]$INFO[%s,  ·  %s ,]$INFO[%s,  ·  %s ,]' % (mi_('audio'), mi_('audio.count'), A(32828), mi_('commentary'), A(32617)),
     '$VAR[VidInfo_AudioCodec]$VAR[VidInfo_AudioChannels]$INFO[ListItem.AudioLanguage,  ·  ,]', ''),
    ('$LOCALIZE[287]', 'MS_FGSSubs',
     '', '$INFO[%s]$INFO[%s,  ·  ,]$INFO[%s,  ·  ,]' % (mi_('subs.count'), mi_('sdh'), mi_('subs.langs')),
     '$INFO[ListItem.SubtitleLanguage]', ''),
    (A(32482), 'MS_FGSFile',
     '$INFO[ListItem.Duration(hh:mm)]', '$INFO[%s,  ·  ,]$INFO[%s,  ·  ,]$INFO[%s,  ·  %s ,]$INFO[%s,  ·  ,]'
     % (mi_('container'), mi_('size'), mi_('chapters'), A(32618), mi_('edition')), '', '')]


def fgs_variables():
    out = ''
    for _cap, name, head, side, kodi, tail in FGS_LINES:
        if name == 'MS_FGSVideo':
            with_side, without = head + side + kodi + tail, head + kodi
        elif name == 'MS_FGSFile':
            with_side, without = head + side, head
        else:
            with_side, without = side, kodi
        out += ('\t<variable name="%s"><value condition="%s">%s</value><value>%s</value></variable><!-- %s -->\n'
                % (name, esc(GL), with_side, without, MARK))
    return out


def fgs_rows():
    y0, rh = 1344, 48
    o = '<!-- %s: the media facts by kind -->' % MARK
    line = ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<texture colordiffuse="24ffffff">common/white.png</texture></control>')
    o += line % (120, y0, 1700, 1) + line % (120, y0, 1, 4 * rh + 1) + line % (1819, y0, 1, 4 * rh + 1) + line % (320, y0, 1, 4 * rh + 1)
    for i, (cap, name, _h, _s, _k, _t) in enumerate(FGS_LINES):
        y = y0 + i * rh
        o += line % (120, y + rh, 1700, 1)
        o += ('<control type="label"><left>144</left><top>%d</top><width>160</width><height>%d</height><aligny>center</aligny><font>st_cap_14</font>'
              '<textcolor>73ffffff</textcolor><label>[UPPERCASE]%s[/UPPERCASE]</label></control>' % (y, rh, cap))
        o += ('<control type="label"><left>344</left><top>%d</top><width>1452</width><height>%d</height><aligny>center</aligny><font>st_small_20</font>'
              '<textcolor>e6ffffff</textcolor><label>$VAR[%s]</label></control>' % (y, rh, name))
    return o


def patch_fgs():
    s = io.open(VI, encoding='utf-8').read()
    a0 = s.index('<include name="VidInfo_PageFGS">')
    if '%s: the media facts by kind' % MARK in s[a0:]:
        a = s.index('<!-- %s: the media facts by kind -->' % MARK, a0)
        b = s.index('</control>', s.index('<label>$VAR[MS_FGSFile]</label>', a)) + len('</control>')
        s = s[:a] + fgs_rows() + s[b:]
    else:
        m = re.compile(r'<control type="image">\s*<left>120</left>\s*<top>1344</top>').search(s, a0)
        a = m.start()
        e = re.compile(r'<control type="image">\s*<left>1819</left>\s*<top>1344</top>').search(s, a)
        b = s.index('</control>', e.end()) + len('</control>')
        old = s[a:b]
        assert old.count('$LOCALIZE[180]') == 1 and old.count('$LOCALIZE[291]') == 1, 'strip not found'
        s = s[:a] + fgs_rows() + s[b:]
    s = re.sub(r'\t<variable name="MS_FGS\w+">.*?</variable><!-- %s -->\n' % re.escape(MARK), '', s)
    c = s.index('\t<include name="VidInfo_PageFGS">')
    s = s[:c] + fgs_variables() + s[c:]
    io.open(VI, 'w', encoding='utf-8', newline='').write(s)
    return 'fgs: done'


def refresh():
    """rebuild the media row include and the player lists from the current facts / sizes"""
    s = io.open(VI, encoding='utf-8').read()
    a = s.index('\t<!-- %s: the "In this file" row' % MARK)
    b = s.index('\t<include name="VidInfo_PageClassic">')
    s = s[:a] + media_row() + s[b:]
    v = '<variable name="VidInfo_Hint">'
    if 'Control.HasFocus(9001)">$LOCALIZE[31629]</value>' in s and A(32832) not in s:
        old = '<value condition="ControlGroup(9100).HasFocus()">$LOCALIZE[31630]</value>'
        assert s.count(old) == 1
        s = s.replace(old, old + '\n\t\t<value condition="$EXP[VidInfo_HasMedia]">%s</value>' % A(32832))
    io.open(VI, 'w', encoding='utf-8', newline='').write(s)
    t = io.open(FP, encoding='utf-8').read()
    a = t.index('<!-- %s: Video | Audio + Subtitles, the lists -->' % MARK)
    b = t.index('<control type="label"><left>136</left><top>750</top>', a)
    t = t[:a] + player_lists() + t[b:]
    io.open(FP, 'w', encoding='utf-8', newline='').write(t)


def player_lists():
    cols = facts('play')
    new = '<!-- %s: Video | Audio + Subtitles, the lists -->' % MARK
    new += column(136, 326, 480, 380, cols[0][0], cols[0][1], PLAY_ST)
    new += column(656, 326, 480, 270, cols[1][0], cols[1][1], PLAY_ST)
    subs = [r for r in cols[2][1] if r[0] in ('$LOCALIZE[287]', A(32829))]
    new += column(656, 600, 480, 140, '$LOCALIZE[287]', subs, PLAY_ST)
    return new


if __name__ == '__main__':
    strings()
    print(patch_info())
    print(patch_story())
    print(patch_player())
    refresh()
    print('refreshed')
    print(patch_fgs())
