# -*- coding: utf-8 -*-
"""0.58.4 fgslast: the last plain menus in the Fused Glass style (mockup board fusion-last-menus).

Part 1 - S-A Search (window 1150): keyboard + results as two connected grid frames. Today's FG_SearchWindow stays
for Fused Glass without the style; FGS_SearchWindow is written into Includes_FGSWin.xml between markers, so the
script can be run again. Ids, probes and click actions are copied from FG_SearchWindow.
"""
import io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X = os.path.join(ROOT, '1080i')


def read(n):
    return io.open(os.path.join(X, n), encoding='utf-8').read()


def write(n, t):
    io.open(os.path.join(X, n), 'w', encoding='utf-8', newline='').write(t)


def put_block(fname, key, body):
    """insert or replace <!-- fgslast:key --> ... <!-- /fgslast:key --> before </includes>"""
    t = read(fname)
    a, b = '<!-- fgslast:%s -->' % key, '<!-- /fgslast:%s -->' % key
    blk = '\t' + a + '\n' + body.rstrip() + '\n\t' + b + '\n'
    if a in t:
        i = t.index(a); j = t.index(b) + len(b)
        while t[i - 1] in ' \t': i -= 1
        if t[j:j + 1] == '\n': j += 1
        t = t[:i] + blk + t[j:]
    else:
        k = t.rindex('</includes>')
        t = t[:k] + blk + t[k:]
    write(fname, t)


STRINGS = {
    32926: {
        'en_gb': 'Type with the keys on the left. Right goes to the results.',
        'cs_cz': 'Pište klávesami vlevo. Doprava přejdete na výsledky.',
        'da_dk': 'Skriv med tasterne til venstre. Højre går til resultaterne.',
        'de_de': 'Mit den Tasten links tippen. Rechts geht zu den Ergebnissen.',
        'el_gr': 'Πληκτρολογήστε με τα πλήκτρα αριστερά. Δεξιά πηγαίνει στα αποτελέσματα.',
        'es_es': 'Escribe con las teclas de la izquierda. Derecha va a los resultados.',
        'fi_fi': 'Kirjoita vasemmalla olevilla näppäimillä. Oikealle pääset tuloksiin.',
        'fr_fr': 'Tapez avec les touches à gauche. Droite mène aux résultats.',
        'hu_hu': 'Írjon a bal oldali billentyűkkel. Jobbra az eredményekhez lép.',
        'it_it': 'Scrivi con i tasti a sinistra. Destra porta ai risultati.',
        'ja_jp': '左のキーで入力します。右で結果へ移動します。',
        'ko_kr': '왼쪽 키로 입력하세요. 오른쪽을 누르면 결과로 이동합니다.',
        'nb_no': 'Skriv med tastene til venstre. Høyre går til resultatene.',
        'nl_nl': 'Typ met de toetsen links. Rechts gaat naar de resultaten.',
        'pl_pl': 'Pisz klawiszami po lewej. W prawo przechodzi do wyników.',
        'pt_br': 'Digite com as teclas à esquerda. Direita vai para os resultados.',
        'pt_pt': 'Escreva com as teclas à esquerda. Direita vai para os resultados.',
        'ru_ru': 'Вводите клавишами слева. Вправо — к результатам.',
        'sv_se': 'Skriv med tangenterna till vänster. Höger går till resultaten.',
        'tr_tr': 'Soldaki tuşlarla yazın. Sağ, sonuçlara gider.',
        'uk_ua': 'Вводьте клавішами ліворуч. Праворуч — до результатів.',
        'zh_cn': '用左侧按键输入。按右键进入结果。',
        'zh_tw': '用左側按鍵輸入。按右鍵進入結果。',
    },
    32927: {'en_gb': 'Field', 'cs_cz': 'Pole', 'da_dk': 'Felt', 'de_de': 'Feld', 'el_gr': 'Πεδίο', 'es_es': 'Campo',
            'fi_fi': 'Kenttä', 'fr_fr': 'Champ', 'hu_hu': 'Mező', 'it_it': 'Campo', 'ja_jp': 'フィールド', 'ko_kr': '필드',
            'nb_no': 'Felt', 'nl_nl': 'Veld', 'pl_pl': 'Pole', 'pt_br': 'Campo', 'pt_pt': 'Campo', 'ru_ru': 'Поле',
            'sv_se': 'Fält', 'tr_tr': 'Alan', 'uk_ua': 'Поле', 'zh_cn': '字段', 'zh_tw': '欄位'},
    32928: {'en_gb': 'Operator', 'cs_cz': 'Operátor', 'da_dk': 'Operator', 'de_de': 'Operator', 'el_gr': 'Τελεστής',
            'es_es': 'Operador', 'fi_fi': 'Operaattori', 'fr_fr': 'Opérateur', 'hu_hu': 'Művelet', 'it_it': 'Operatore',
            'ja_jp': '演算子', 'ko_kr': '연산자', 'nb_no': 'Operator', 'nl_nl': 'Operator', 'pl_pl': 'Operator',
            'pt_br': 'Operador', 'pt_pt': 'Operador', 'ru_ru': 'Оператор', 'sv_se': 'Operator', 'tr_tr': 'İşleç',
            'uk_ua': 'Оператор', 'zh_cn': '运算符', 'zh_tw': '運算子'},
}


def add_strings():
    L = os.path.join(ROOT, 'language')
    for d in sorted(os.listdir(L)):
        lang = d.split('.')[-1]
        p = os.path.join(L, d, 'strings.po')
        t = io.open(p, encoding='utf-8').read()
        for sid, tr in sorted(STRINGS.items()):
            if 'msgctxt "#%d"' % sid in t:
                continue
            ms = '' if lang == 'en_gb' else tr[lang]
            t = t.rstrip('\n') + '\n\nmsgctxt "#%d"\nmsgid "%s"\nmsgstr "%s"\n' % (sid, tr['en_gb'], ms)
        io.open(p, 'w', encoding='utf-8', newline='').write(t)


LINE = '14ffffff'      # cell hairlines (8 %)
FRAME = '24ffffff'     # frame lines


def img(l, t, w, h, col=LINE, tex='common/white.png', vis=None, extra=''):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>%s'
            '<texture colordiffuse="%s">%s</texture>%s</control>' % (l, t, w, h, extra, col, tex, v))


def frame(l, t, w, h, fill='$VAR[FG_Frost]'):
    return (img(l, t, w, h, fill) +
            '<control type="group"><left>%d</left><top>%d</top><include content="FGS_LineFrame">'
            '<param name="w" value="%d"/><param name="h" value="%d"/></include></control>' % (l, t, w, h))


FOCUS = '<texture border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texture>'


def focusbar(w, h, cid):
    return ('<control type="image"><left>0</left><top>0</top><width>%d</width><height>%d</height>%s'
            '<visible>Control.HasFocus(%s)</visible></control>' % (w, h, FOCUS, cid))


def lab(l, t, w, h, label, font, col, align='left', vis=None):
    v = '<visible>%s</visible>' % vis if vis else ''
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align>'
            '<aligny>center</aligny><font>%s</font><textcolor>%s</textcolor><selectedcolor>%s</selectedcolor>'
            '<label>%s</label>%s</control>' % (l, t, w, h, align, font, col, col, label, v))


def search():
    t = read('Includes_Fused.xml')
    s = t[t.index('<include name="FG_SearchWindow">'):t.index('<include name="FG_H_SearchPage">')]
    probes = s[s.index('<!-- the query encoder'):s.index('<include>AG_Background</include>')]
    keys = re.search(r'<control type="panel" id="9120">.*?(<content>.*?</content>)', s, re.S).group(1)
    oright = re.search(r'<control type="panel" id="9120">.*?<onleft>noop</onleft>(<onright.*?)\n', s, re.S).group(1)
    g9121 = re.search(r'<control type="grouplist" id="9121">(.*?)</control>\s*<!-- results', s, re.S).group(1)
    kb_clicks = [re.findall(r'<onclick>[^<]*</onclick>', b) for b in re.findall(r'<control type="button">.*?</control>', g9121, re.S)]
    kb_labels = [re.search(r'<label>([^<]*)</label>', b).group(1) for b in re.findall(r'<control type="button">.*?</control>', g9121, re.S)]
    status = re.findall(r'<control type="label"><left>700</left><top>148</top>.*?</control>', s)
    field_clicks = ''.join(re.findall(r'<onclick>[^<]*</onclick>', re.search(r'<control type="button" id="9130">.*?</control>', s, re.S).group(0)))
    also = []
    for bid in ('91051', '91052', '91053', '91054'):
        b = re.search(r'<control type="button" id="%s">.*?</control>' % bid, s, re.S).group(0)
        also.append((bid, re.search(r'<label>([^<]*)</label>', b).group(1), ''.join(re.findall(r'<onclick>[^<]*</onclick>', b))))
    assert len(kb_clicks) == 3 and len(status) == 2

    TV = 'Integer.IsGreater(Container(9111).NumItems,0)'
    MV = 'Integer.IsGreater(Container(9112).NumItems,0)'
    KX, KY, KW, KH = 60, 140, 600, 640
    RX, RY, RW, RH = 680, 140, 980, 640
    o = ['<include name="FGS_SearchWindow">', probes.strip(),
         '<include>AG_Background</include>',
         img(0, 0, 1920, 1080, '99000000'),
         '<include content="FGS_DlgHeader"><param name="lead" value="$LOCALIZE[137]"/><param name="leadvis" value="true"/>'
         '<param name="label" value="$INFO[Window(Home).Property(aeon.q)]"/></include>',
         '<include>Aeon_ClockBox</include>',
         frame(KX, KY, KW, KH), frame(RX, RY, RW, RH)]
    # the field: a full-width row at the top of the keyboard frame; OK opens Kodi's keyboard
    o.append('<control type="button" id="9130"><left>%d</left><top>%d</top><width>%d</width><height>80</height>'
             '<label>$VAR[FG_SearchField]</label><font>hm_ui_30_semibold</font><textoffsetx>82</textoffsetx><aligny>center</aligny>'
             '<textcolor>ffffffff</textcolor><focusedcolor>ffffffff</focusedcolor><texturenofocus/>'
             '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>%s'
             '<onup>noop</onup><ondown>9120</ondown><onleft>noop</onleft>%s<include>FGS_RowAnim</include></control>'
             % (KX + 1, KY + 1, KW - 1, field_clicks, oright))
    o.append(img(KX + 1, KY + 80, KW - 1, 1, LINE))
    o.append(img(KX + 26, KY + 22, 36, 36, '99ffffff', 'aeon/icons/search.png', extra='<aspectratio>keep</aspectratio>'))
    # the keys: 6 x 6 cells of 100 x 80
    cell = (img(99, 0, 1, 80) + img(0, 79, 100, 1))
    keyl = lab(0, 0, 100, 80, '$INFO[ListItem.Label]', 'hm_ui_30_semibold', 'e6ffffff', 'center')
    keyf = lab(0, 0, 100, 80, '$INFO[ListItem.Label]', 'hm_ui_30_semibold', 'ffffffff', 'center')
    o.append('<control type="panel" id="9120"><left>%d</left><top>%d</top><width>%d</width><height>480</height>'
             '<orientation>vertical</orientation><scrolltime>0</scrolltime>'
             '<onup>9130</onup><ondown>9121</ondown><onleft>noop</onleft>%s'
             '<itemlayout width="100" height="80">%s%s</itemlayout>'
             '<focusedlayout width="100" height="80">%s%s%s</focusedlayout>%s</control>'
             % (KX, KY + 81, KW, oright, cell, keyl, cell, focusbar(100, 80, 9120), keyf, keys))
    # space / delete / clear: three cells of 200 across the bottom of the frame
    btns = []
    for lbl, clicks in zip(kb_labels, kb_clicks):
        btns.append('<control type="button"><width>200</width><height>79</height><label>[UPPERCASE]%s[/UPPERCASE]</label>'
                    '<font>hm_cap_20</font><align>center</align><aligny>center</aligny><textcolor>c7ffffff</textcolor>'
                    '<focusedcolor>ffffffff</focusedcolor><texturenofocus/>'
                    '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>%s'
                    '<include>FGS_RowAnim</include></control>' % (lbl, ''.join(clicks)))
    o.append('<control type="grouplist" id="9121"><left>%d</left><top>%d</top><width>%d</width><height>79</height>'
             '<orientation>horizontal</orientation><itemgap>0</itemgap><onup>9120</onup><ondown>noop</ondown><onleft>noop</onleft>%s%s</control>'
             % (KX + 1, KY + 561, KW - 1, oright, ''.join(btns)))
    o.append(img(KX + 200, KY + 561, 1, 79) + img(KX + 400, KY + 561, 1, 79))
    # results: section heads + rows of 150
    for st in status:
        o.append(st.replace('<left>700</left><top>148</top><width>1100</width>', '<left>%d</left><top>%d</top><width>%d</width>' % (RX + 24, RY + 8, RW - 48)))

    def head(label):
        return lab(24, 0, RW - 48, 56, label, 'hm_cap_16', '80ffffff') + img(0, 55, RW - 2, 1)

    row_tv = (img(0, 149, RW - 2, 1) +
              img(24, 18, 204, 114, 'ffffffff', '$INFO[ListItem.Art(landscape)]', vis='!String.IsEmpty(ListItem.Art(landscape))', extra='<aspectratio>scale</aspectratio>') +
              img(24, 18, 204, 114, 'ffffffff', '$INFO[ListItem.Art(fanart)]', vis='String.IsEmpty(ListItem.Art(landscape))', extra='<aspectratio>scale</aspectratio>') +
              lab(252, 26, RW - 290, 44, '$INFO[ListItem.Label]', 'hm_ui_30_semibold', 'ffffffff') +
              lab(252, 74, RW - 290, 36, '$INFO[ListItem.Year]$INFO[ListItem.Studio, · ,]$INFO[ListItem.Property(TotalSeasons), · , $LOCALIZE[33054]]$INFO[ListItem.MPAA, · ,]', 'hm_ui_22', '99ffffff'))
    row_mv = (img(0, 149, RW - 2, 1) +
              img(24, 14, 82, 122, 'ffffffff', '$INFO[ListItem.Art(poster)]', extra='<aspectratio>scale</aspectratio>') +
              lab(130, 26, RW - 170, 44, '$INFO[ListItem.Label]', 'hm_ui_30_semibold', 'ffffffff') +
              lab(130, 74, RW - 170, 36, '$INFO[ListItem.Year]$INFO[ListItem.Genre, · ,]$INFO[ListItem.MPAA, · ,]', 'hm_ui_22', '99ffffff'))

    def lst(lid, row, nav, content):
        return ('<control type="list" id="%s"><top>56</top><width>%d</width><height>300</height>'
                '<orientation>vertical</orientation><scrolltime tween="cubic" easing="out">200</scrolltime>%s<onback>9120</onback>'
                '<itemlayout width="%d" height="150">%s</itemlayout>'
                '<focusedlayout width="%d" height="150">%s%s</focusedlayout>'
                '<content target="videos" limit="30" browse="never">%s</content></control>'
                % (lid, RW - 2, nav, RW - 2, row, RW - 2, focusbar(RW - 2, 150, lid), row, content))

    nav_tv = ('<onleft>9120</onleft><onup>9130</onup><ondown condition="%s">9102</ondown><ondown condition="!%s">9105</ondown>' % (MV, MV))
    nav_mv = ('<onleft>9120</onleft><onup condition="%s">9101</onup><onup condition="!%s">9130</onup><ondown>9105</ondown>' % (TV, TV))
    g = ['<control type="grouplist" id="9100"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
         '<orientation>vertical</orientation><itemgap>0</itemgap><onup>9130</onup><onleft>9120</onleft>' % (RX + 1, RY + 1, RW - 2, RH - 2)]
    g.append('<control type="group"><width>%d</width><height>206</height><visible>%s</visible>%s%s</control>'
             % (RW - 2, TV, head('[UPPERCASE]$LOCALIZE[20343]$INFO[Container(9111).NumItems, · ,][/UPPERCASE]'), lst('9101', row_tv, nav_tv, '$VAR[FG_SearchTV]')))
    g.append('<control type="group"><width>%d</width><height>150</height><visible>Integer.IsGreater(Container(9111).NumItems,1)</visible></control>' % (RW - 2))
    g.append('<control type="group"><width>%d</width><height>206</height><visible>%s</visible>%s%s</control>'
             % (RW - 2, MV, head('[UPPERCASE]$ADDON[skin.aeon.fuse 31331]$INFO[Container(9112).NumItems, · ,][/UPPERCASE]'), lst('9102', row_mv, nav_mv, '$VAR[FG_SearchMovies]')))
    g.append('<control type="group"><width>%d</width><height>150</height><visible>Integer.IsGreater(Container(9112).NumItems,1)</visible></control>' % (RW - 2))
    widths = (180, 180, 420, RW - 2 - 780)
    ab = []
    for (bid, lbl, clicks), w in zip(also, widths):
        ab.append('<control type="button" id="%s"><width>%d</width><height>80</height><label>[UPPERCASE]%s[/UPPERCASE]</label>'
                  '<font>hm_cap_20</font><align>center</align><aligny>center</aligny><textcolor>c7ffffff</textcolor>'
                  '<focusedcolor>ffffffff</focusedcolor><texturenofocus/>'
                  '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>%s'
                  '<include>FGS_RowAnim</include></control>' % (bid, w, lbl, clicks))
    g.append('<control type="group"><width>%d</width><height>136</height><visible>!String.IsEmpty(Window(Home).Property(aeon.q))</visible>%s'
             '<control type="grouplist" id="9105"><top>56</top><width>%d</width><height>80</height><orientation>horizontal</orientation><itemgap>0</itemgap>'
             '<onleft>9120</onleft><ondown>noop</ondown><onback>9120</onback>'
             '<onup condition="%s">9102</onup><onup condition="!%s + %s">9101</onup><onup condition="!%s + !%s">9130</onup>%s</control>%s</control>'
             % (RW - 2, head('[UPPERCASE]$ADDON[skin.aeon.fuse 32520][/UPPERCASE]'), RW - 2, MV, MV, TV, MV, TV, ''.join(ab),
                img(180, 56, 1, 80) + img(360, 56, 1, 80) + img(780, 56, 1, 80)))
    g.append('</control>')
    o.append(''.join(g))
    o.append('<include content="FGS_DlgHint"><param name="label" value="$ADDON[skin.aeon.fuse 32926]"/></include>')
    o.append('</include>')
    put_block('Includes_FGSWin.xml', 'search', '\t' + '\n\t\t'.join(o))
    w = read('Custom_1150_Search.xml')
    old = '<include condition="Skin.HasSetting(aeon.fglass)">FG_SearchWindow</include>'
    new = ('<include condition="Skin.HasSetting(aeon.fglass) + $EXP[FGS]">FGS_SearchWindow</include>\n'
           '\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_SearchWindow</include>')
    if old in w:
        write('Custom_1150_Search.xml', w.replace(old, new))


def split_window(fname, key, fgs_name):
    """move a window's <controls> body into <key>_Classic (Includes_FGSWin.xml) once; the window then picks the
    Fused Glass style include or the classic one when it loads"""
    w = read(fname)
    if '>%s_Classic<' % key in w:
        return
    a = w.index('<controls>') + len('<controls>'); b = w.rindex('</controls>')
    body = w[a:b]
    put_block('Includes_FGSWin.xml', key + '_classic', '\t<include name="%s_Classic">%s\t</include>' % (key, body))
    w = (w[:a] + '\n\t\t<include condition="$EXP[FGS]">%s</include>\n\t\t<include condition="!$EXP[FGS]">%s_Classic</include>\n\t' % (fgs_name, key) + w[b:])
    write(fname, w)


def colrow(cid, y, w, label, extra=''):
    return ('<control type="button" id="%s"><left>0</left><top>%d</top><width>%d</width><height>70</height>'
            '<label>%s</label><label2>›</label2><font>hm_ui_24</font><textoffsetx>24</textoffsetx><aligny>center</aligny>'
            '<textcolor>d9ffffff</textcolor><focusedcolor>ffffffff</focusedcolor><texturenofocus/>'
            '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>%s'
            '<include>FGS_RowAnim</include></control>' % (cid, y, w, label, extra))


def cellbtn(cid, w, h, label, extra=''):
    return ('<control type="button" id="%s"><width>%d</width><height>%d</height><label>[UPPERCASE]%s[/UPPERCASE]</label>'
            '<font>hm_cap_20</font><align>center</align><aligny>center</aligny><textcolor>c7ffffff</textcolor>'
            '<focusedcolor>ffffffff</focusedcolor><texturenofocus/>'
            '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>%s'
            '<include>FGS_RowAnim</include></control>' % (cid, w, h, label, extra))


def rule():
    """R-C: the rule as a full-height column on the right; the playlist editor stays visible, faded, on the left"""
    CX, CW = 980, 940
    W = CW - 2
    o = ['<include name="FGS_SPRule">',
         img(0, 0, CX, 1080, '8c000000'),
         img(CX, 0, CW, 1080, 'ff0b0c0f'),
         img(CX, 0, 1, 1080, FRAME), img(1919, 0, 1, 1080, FRAME),
         '<control type="group"><left>%d</left><top>140</top>' % (CX + 1),
         '<control type="label" id="2"><left>24</left><top>0</top><width>%d</width><height>70</height><aligny>center</aligny>'
         '<font>hm_ui_24_bold</font><textcolor>ffffffff</textcolor><label>[UPPERCASE]$LOCALIZE[21421][/UPPERCASE]</label></control>' % (W - 48),
         img(0, 69, W, 1)]
    for y, lbl in ((92, '$ADDON[skin.aeon.fuse 32927]'), (212, '$ADDON[skin.aeon.fuse 32928]'), (332, '$ADDON[skin.aeon.fuse 31275]')):
        o.append(lab(24, y - 2, W - 48, 30, '[UPPERCASE]%s[/UPPERCASE]' % lbl, 'hm_cap_16', '80ffffff'))
    o.append('<control type="grouplist" id="9001"><left>0</left><top>120</top><width>%d</width><height>310</height>'
             '<orientation>vertical</orientation><itemgap>50</itemgap><usecontrolcoords>false</usecontrolcoords>'
             '<onup>9000</onup><ondown>9000</ondown>' % W)
    o.append(colrow('15', 0, W, '').replace('<left>0</left><top>0</top>', ''))
    o.append(colrow('16', 0, W, '').replace('<left>0</left><top>0</top>', ''))
    o.append('<control type="grouplist" id="9002"><width>%d</width><height>70</height><orientation>horizontal</orientation><itemgap>0</itemgap>'
             '<control type="edit" id="17"><width>%d</width><height>70</height><font>hm_ui_24</font><textoffsetx>24</textoffsetx>'
             '<aligny>center</aligny><textcolor>ffffffff</textcolor><focusedcolor>ffffffff</focusedcolor>'
             '<hinttext>$LOCALIZE[31275]</hinttext><texturenofocus/>'
             '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus></control>'
             '%s</control>' % (W, W - 300, cellbtn('20', 300, 70, '$LOCALIZE[1024]…')))
    o.append('</control>')
    for y in (189, 309, 429):
        o.append(img(0, y, W, 1))
    o.append(img(W - 300, 360, 1, 70))
    o.append(img(0, 650, W, 1))
    o.append('<control type="grouplist" id="9000"><left>0</left><top>651</top><width>%d</width><height>79</height>'
             '<orientation>horizontal</orientation><itemgap>0</itemgap><onup>9002</onup><ondown>15</ondown>%s%s</control>'
             % (W, cellbtn('18', W // 2, 79, '$LOCALIZE[186]'), cellbtn('19', W - W // 2, 79, '$LOCALIZE[222]')))
    o.append(img(W // 2, 651, 1, 79))
    o.append('</control>')
    o.append('</include>')
    put_block('Includes_FGSWin.xml', 'rule', '\t' + '\n\t\t'.join(o))
    split_window('SmartPlaylistRule.xml', 'SPRule', 'FGS_SPRule')


def guidesearch():
    """G-B: today's two columns of options as one connected grid; the field + SEARCH on top, SAVE / RESET / CANCEL under"""
    FX, FY, FW = 160, 140, 1600
    CW = 800
    L = [('radiobutton', '10', 19134, '12'), ('radiobutton', '11', 19135, '13'), ('edit', '14', 19128, '16'),
         ('edit', '15', 19129, '17'), ('radiobutton', '30', 19339, '31'), ('spincontrolex', '18', 515, '19'),
         ('radiobutton', '20', 19132, '21'), ('radiobutton', '22', 19123, '23'), ('radiobutton', '24', 19124, '27')]
    R = [('spincontrolex', '12', 19130, '10'), ('spincontrolex', '13', 19131, '11'), ('edit', '16', 19126, '14'),
         ('edit', '17', 19127, '15'), ('radiobutton', '31', 19340, '30'), ('radiobutton', '19', 19121, '18'),
         ('spincontrolex', '21', 19141, '20'), ('spincontrolex', '23', 19148, '22'), ('radiobutton', '27', 19125, '24')]

    def ctl(kind, cid, sid, partner, side):
        w = CW - 1
        extra = ''
        if kind == 'radiobutton':
            extra = '<include>FGS_RadioTex</include><radioposx>%d</radioposx>' % (w - 24 - 64)
        elif kind == 'spincontrolex':
            extra = '<include>FGS_SpinTex</include>'
        return ('<control type="%s" id="%s"><width>%d</width><include>FGS_DlgRow</include><label>$LOCALIZE[%d]</label>'
                '<textcolor>a6ffffff</textcolor>%s<%s>%s</%s></control>' % (kind, cid, w, sid, extra, side, partner, side))

    H = 81 + 9 * 70 + 80
    o = ['<include name="FGS_GuideSearch"><control type="group">',
         '<include>FGS_DlgBack</include>', '<include>Aeon_ClockBox</include>',
         '<control type="label" id="2"><visible>false</visible></control>',
         '<include content="FGS_DlgHeader"><param name="lead" value="$LOCALIZE[19020]"/><param name="leadvis" value="true"/>'
         '<param name="label" value="$LOCALIZE[19142]"/></include>',
         frame(FX, FY, FW, H),
         '<control type="group"><left>%d</left><top>%d</top>' % (FX + 1, FY + 1),
         '<control type="edit" id="9"><left>0</left><top>0</top><width>1369</width><height>79</height><font>hm_ui_30_semibold</font>'
         '<textoffsetx>82</textoffsetx><aligny>center</aligny><textcolor>ffffffff</textcolor><focusedcolor>ffffffff</focusedcolor>'
         '<hinttext>$LOCALIZE[137]</hinttext><texturenofocus/>'
         '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>'
         '<onleft>noop</onleft><onright>26</onright><onup>25</onup><ondown>10</ondown></control>',
         img(26, 22, 36, 36, '99ffffff', 'aeon/icons/search.png', extra='<aspectratio>keep</aspectratio>'),
         '<control type="group"><left>1369</left><top>0</top>' +
         cellbtn('26', FW - 2 - 1369, 79, '$LOCALIZE[137]', '<onleft>9</onleft><onright>noop</onright><onup>25</onup><ondown>12</ondown>')
         .replace('<control type="button" id="26">', '<control type="button" id="26"><left>0</left><top>0</top>') + '</control>',
         img(1368, 0, 1, 79), img(0, 79, FW - 2, 1)]
    o.append('<control type="grouplist" id="5000"><left>0</left><top>80</top><width>%d</width><height>630</height>'
             '<orientation>vertical</orientation><itemgap>0</itemgap><onleft>noop</onleft><onright>6000</onright><onup>9</onup><ondown>9000</ondown>%s</control>'
             % (CW - 1, ''.join(ctl(k, c, s, pt, 'onright') for k, c, s, pt in L)))
    o.append('<control type="grouplist" id="6000"><left>%d</left><top>80</top><width>%d</width><height>630</height>'
             '<orientation>vertical</orientation><itemgap>0</itemgap><onleft>5000</onleft><onright>noop</onright><onup>26</onup><ondown>9000</ondown>%s</control>'
             % (CW, CW - 2, ''.join(ctl(k, c, s, pt, 'onleft') for k, c, s, pt in R)))
    o.append(img(CW - 1, 80, 1, 630))
    y = 80 + 630
    bw = (FW - 2) // 3
    o.append(img(0, y, FW - 2, 1))
    o.append('<control type="grouplist" id="9000"><left>0</left><top>%d</top><width>%d</width><height>79</height>'
             '<orientation>horizontal</orientation><itemgap>0</itemgap><onup>5000</onup><ondown>9</ondown><onleft>noop</onleft><onright>noop</onright>%s%s%s</control>'
             % (y + 1, FW - 2, cellbtn('29', bw, 79, '$LOCALIZE[190]'), cellbtn('28', bw, 79, '$LOCALIZE[13007]'),
                cellbtn('25', FW - 2 - 2 * bw, 79, '$LOCALIZE[222]')))
    o.append(img(bw, y + 1, 1, 79) + img(2 * bw, y + 1, 1, 79))
    o.append('</control></control></include>')
    put_block('Includes_FGSWin.xml', 'guidesearch', '\t' + '\n\t\t'.join(o))
    split_window('DialogPVRGuideSearch.xml', 'GuideSearch', 'FGS_GuideSearch')


def chapters():
    """C-B: chapters + bookmarks as rows with their picture in a full-height column on the right; the rows end on the
    scroll bar's left line, so the focus bar never covers the scroll bar"""
    CX = 1200
    W = 1919 - CX - 1 - 20          # row width: frame line to the gutter's left line (gutter = 20 incl. its lines)
    RY, RH, N = 141, 112, 7
    o = ['<include name="FGS_Bookmarks">',
         '<include>FG_NowPill</include>',
         img(CX, 0, 1920 - CX, 1080, 'db090a0d'), img(CX, 0, 1, 1080, FRAME), img(1919, 0, 1, 1080, FRAME),
         '<control type="group"><left>%d</left><top>0</top>' % (CX + 1),
         lab(24, 0, W - 48, 70, '[UPPERCASE]$LOCALIZE[31564] &amp; $LOCALIZE[298][/UPPERCASE][COLOR 8cffffff]$INFO[Container(11).NumItems,   ,][/COLOR]',
             'hm_ui_24_bold', 'ffffffff'),
         img(0, 69, 1918 - CX, 1)]
    bw = (1918 - CX) // 3
    btn = []
    for cid, sid, w, l, r in (('2', 294, bw, '4', '3'), ('3', 296, bw, '2', '4'), ('4', 20406, 1918 - CX - 2 * bw, '3', '2')):
        btn.append(cellbtn(cid, w, 70, '$LOCALIZE[%d]' % sid,
                           '<wrapmultiline>true</wrapmultiline><disabledcolor>4dffffff</disabledcolor><onleft>%s</onleft><onright>%s</onright><ondown>11</ondown>' % (l, r))
                   .replace('<font>hm_cap_20</font>', '<font>hm_cap_16</font><textoffsetx>16</textoffsetx>'))
    o.append('<control type="grouplist" id="9001"><left>0</left><top>70</top><width>%d</width><height>70</height>'
             '<orientation>horizontal</orientation><itemgap>0</itemgap>%s</control>' % (1918 - CX, ''.join(btn)))
    o.append(img(bw, 70, 1, 70) + img(2 * bw, 70, 1, 70) + img(0, 140, 1918 - CX, 1))
    o.append(lab(24, RY + 20, W - 48, 40, '$ADDON[skin.aeon.fuse 31276]', 'hm_ui_22', '99ffffff', vis='Integer.IsEqual(Container(11).NumItems,0)'))
    thumb = ('<control type="image"><left>24</left><top>14</top><width>150</width><height>84</height><texture colordiffuse="1affffff">common/white.png</texture></control>'
             '<control type="label"><left>24</left><top>14</top><width>150</width><height>84</height><align>center</align><aligny>center</aligny>'
             '<font>pl_num_20</font><textcolor>66ffffff</textcolor><label>$INFO[ListItem.Label2]</label></control>'
             '<control type="image"><left>24</left><top>14</top><width>150</width><height>84</height><aspectratio>scale</aspectratio><fadetime>120</fadetime>'
             '<texture background="true">$VAR[OSD_ChapThumb]</texture>'
             '<visible>!String.IsEmpty(Window(Home).Property(aeon.chap.prefix)) + !String.IsEmpty(ListItem.Property(resumepoint))</visible></control>'
             '<control type="image"><left>24</left><top>14</top><width>150</width><height>84</height><aspectratio>scale</aspectratio><fadetime>120</fadetime>'
             '<texture background="true">$INFO[ListItem.Art(thumb)]</texture><visible>!String.IsEmpty(ListItem.Art(thumb))</visible></control>')
    now = '!String.IsEmpty(ListItem.Property(chapter)) + Integer.IsEqual(ListItem.Property(chapter),Player.Chapter)'

    def rowc(col):
        return (img(0, RH - 1, W, 1) + thumb +
                lab(196, 18, W - 220, 40, '$INFO[ListItem.Label]', 'hm_ui_24_semibold', col) +
                lab(196, 58, W - 220, 34, '$INFO[ListItem.Label2][COLOR fg_mark]$VAR[FGS_ChapNow][/COLOR]', 'hm_small_20', '8cffffff'))
    o.append('<control type="list" id="11"><left>0</left><top>%d</top><width>%d</width><height>%d</height>'
             '<orientation>vertical</orientation><onup>9001</onup><ondown>noop</ondown><onleft>noop</onleft><onright>60</onright>'
             '<pagecontrol>60</pagecontrol><preloaditems>2</preloaditems><scrolltime tween="cubic" easing="out">200</scrolltime>'
             '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s%s</focusedlayout></control>'
             % (RY, W, RH * N, W, RH, rowc('d9ffffff'), W, RH, focusbar(W, RH, 11), rowc('ffffffff')))
    o.append('<include content="AG_Scrollbar"><param name="id" value="60"/><param name="left" value="%d"/><param name="top" value="%d"/>'
             '<param name="height" value="%d"/><param name="onleft" value="11"/></include>' % (W + 7, RY, 1080 - RY))
    o.append('</control>')
    o.append('</include>')
    o.append('<variable name="FGS_ChapNow"><value condition="%s">  ·  $LOCALIZE[31017]</value><value></value></variable>' % now)
    put_block('Includes_FGSWin.xml', 'chapters', '\t' + '\n\t\t'.join(o))
    w = read('VideoOSDBookmarks.xml')
    old = '<include condition="Skin.HasSetting(aeon.fglass)">FG_Bookmarks</include>'
    new = ('<include condition="Skin.HasSetting(aeon.fglass) + $EXP[FGS]">FGS_Bookmarks</include>\n'
           '\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_Bookmarks</include>')
    if old in w:
        write('VideoOSDBookmarks.xml', w.replace(old, new))


def planner():
    """P-A (Day) + P-C (Week): one frame; the toolbar and the seven days as connected cells on top; Day = rows of 120,
    Week = seven connected columns of cells. Ids, paths and helper actions are today's (FG_PlannerTop / FG_PlannerWeek)."""
    f = read('Includes_Fused.xml')
    top = f[f.index('<include name="FG_PlannerTop">'):f.index('<include name="FG_PlannerWeek">')]
    wk = f[f.index('<include name="FG_PlannerWeek">'):f.index('</include>', f.index('<include name="FG_PlannerWeek">'))]
    bgs = re.findall(r'\t\t<control type="group">\s*<visible>String\.(?:IsEmpty|IsEqual)\(Skin\.String\(aeon\.planner\.bg\).*?\n\t\t</control>', top, re.S)
    assert len(bgs) == 2, len(bgs)
    btns = re.findall(r'<control type="button" id="940\d">.*?</control>(?=\s*(?:<control type="button"|</control>))', top, re.S)
    assert len(btns) == 4, len(btns)
    FX, FY, FW = 60, 120, 1800
    IW = FW - 2
    TB, DC = 70, 90                  # toolbar row, day cells row
    RY = TB + 1 + DC + 1             # rows start (inside the frame)
    RH, N = 120, 5
    H = RY + RH * N
    DAY = 'String.IsEqual(Window(Home).Property(aeon.planner.mode),day)'
    WEEK = 'String.IsEqual(Window(Home).Property(aeon.planner.mode),week)'
    o = ['<include name="FGS_PlannerTop">'] + bgs + [
         '<include content="FGS_DlgHeader"><param name="lead" value="$VAR[FG_PlCaption]"/><param name="leadvis" value="true"/><param name="label" value=""/></include>',
         '<include>Aeon_ClockBox</include>', frame(FX, FY, FW, H, 'a80e0f13'),
         '<control type="group"><left>%d</left><top>%d</top>' % (FX + 1, FY + 1)]
    cw = 300
    nb = []
    for b in btns:
        b = re.sub(r'<width min="\d+" max="\d+">auto</width><height>44</height>', '<width>%d</width><height>%d</height>' % (cw, TB - 1), b)
        b = b.replace('<font>hm_ui_22_semibold</font>', '<font>hm_cap_20</font>')
        b = b.replace('<include>Pl_PillNoFocus</include><include>Pl_PillFocus</include>',
                      '<texturenofocus/><texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>')
        b = b.replace('<focusedcolor>aeon_onbar</focusedcolor>', '<focusedcolor>ffffffff</focusedcolor>').replace('<textcolor>ffffffff</textcolor>', '<textcolor>c7ffffff</textcolor>', 1)
        b = re.sub(r'<label>(.*?)</label>', lambda m: '<label>[UPPERCASE]%s[/UPPERCASE]</label>' % m.group(1), b, count=1)
        nb.append(b)
    o.append('<control type="grouplist" id="9400"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
             '<orientation>horizontal</orientation><itemgap>0</itemgap><onleft>noop</onleft><onright>noop</onright>%s</control>'
             % (cw * 4, TB - 1, ''.join(nb)))
    o.append(''.join(img(cw * k, 0, 1, TB - 1) for k in (1, 2, 3, 4)))
    o.append(lab(cw * 4 + 30, 0, IW - cw * 4 - 54, TB - 1, '$VAR[FG_PlHeadline]', 'hm_ui_28_bold', 'ffffffff'))
    o.append(img(0, TB - 1, IW, 1))
    # the seven days
    dw = IW // 7
    for i in range(7):
        c = 'Window(Home).Property(aeon.planner.c%d.' % (i + 1)
        x = i * dw
        w = dw if i < 6 else IW - 6 * dw
        sel = '!String.IsEmpty(%ssel))' % c
        cell = ['<control type="group"><left>%d</left><top>%d</top>' % (x, TB),
                '<animation effect="fade" start="100" end="45" time="0" condition="!String.IsEmpty(%spast)) + !Skin.HasSetting(aeon.planner.past)">Conditional</animation>' % c +
                '<animation effect="fade" start="100" end="75" time="0" condition="!String.IsEmpty(%spast)) + Skin.HasSetting(aeon.planner.past)">Conditional</animation>' % c,
                img(0, 0, w, DC - 1, '1fffffff', vis=sel),
                img(0, DC - 5, w, 4, 'fg_mark', vis='!String.IsEmpty(%stoday))' % c),
                lab(24, 14, w - 90, 30, '[UPPERCASE]$INFO[%sname)][/UPPERCASE]' % c, 'hm_small_20_bold', 'ffffffff'),
                lab(24, 46, w - 90, 30, '$INFO[%snum)]' % c, 'hm_small_20', '8cffffff'),
                lab(w - 80, 0, 56, DC - 1, '$INFO[%scount)]' % c, 'hm_ui_24_semibold', 'b3ffffff', 'right', vis='!String.IsEqual(%scount),0)' % c),
                lab(w - 80, 0, 56, DC - 1, '–', 'hm_ui_24_semibold', '59ffffff', 'right', vis='String.IsEqual(%scount),0)' % c)]
        if i:
            cell.append(img(0, 0, 1, DC - 1))
        cell.append('</control>')
        o.append(''.join(cell))
    o.append(img(0, TB + DC, IW, 1))
    o.append('</control></include>')
    put_block('Includes_FGSWin.xml', 'plannertop', '\t' + '\n\t\t'.join(o))

    # ---- Day: rows of 120 (time column = the episode code / year: the planner knows days, not air times)
    RW = IW - 21
    def drow(col):
        return (img(0, RH - 1, RW, 1) +
                lab(0, 0, 120, RH, '$VAR[FGS_PlCode]', 'hm_ui_24_semibold', 'ffffffff', 'center') + img(120, 0, 1, RH - 1) +
                img(144, 16, 157, 88, 'ffffffff', '$VAR[Aeon_Pl_Thumb]', extra='<aspectratio>scale</aspectratio>') +
                '<include content="Aeon_PlInLibDot"><param name="x" value="270"/><param name="y" value="22"/></include>' +
                lab(325, 22, RW - 325 - 360, 40, '[UPPERCASE]$VAR[Aeon_Pl_Title][/UPPERCASE]', 'hm_ui_24_bold', col) +
                lab(325, 62, RW - 325 - 360, 34, '$VAR[FGS_PlSub]', 'hm_small_20', '99ffffff') +
                lab(RW - 340, 0, 316, RH, '$VAR[FGS_PlRight]', 'hm_cap_16', '80ffffff', 'right'))
    d = ['<include name="FGS_PlannerDay">',
         '<control type="group"><left>%d</left><top>%d</top><visible>%s</visible>' % (FX + 1, FY + 1 + RY, DAY),
         '<control type="list" id="9500"><left>0</left><top>0</top><width>%d</width><height>%d</height>'
         '<animation effect="fade" start="100" end="0" time="150" condition="Container(9500).IsUpdating">Conditional</animation>'
         '<pagecontrol>9580</pagecontrol><orientation>vertical</orientation><scrolltime tween="cubic" easing="out">200</scrolltime>'
         '<onleft>RunScript(script.aeon.helper,planner,prev)</onleft><onright>RunScript(script.aeon.helper,planner,next)</onright>'
         '<onup>9400</onup><ondown>noop</ondown><onclick>noop</onclick>'
         '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s%s</focusedlayout>'
         '<content target="videos">$VAR[Aeon_Pl_DayPath]</content></control>'
         % (RW, RH * N, RW, RH, drow('ffffffff'), RW, RH, focusbar(RW, RH, 9500), drow('ffffffff')),
         lab(24, 0, RW - 48, RH, '$LOCALIZE[31893]', 'hm_ui_24', '80ffffff',
             vis='Integer.IsEqual(Container(9500).NumItems,0) + !Container(9500).IsUpdating + String.IsEmpty(Window(Home).Property(aeon.planner.busy))'),
         '<control type="group"><visible>Container(9500).IsUpdating | [Integer.IsEqual(Container(9500).NumItems,0) + !String.IsEmpty(Window(Home).Property(aeon.planner.busy))]</visible>'
         '<animation type="Visible"><effect type="fade" start="0" end="100" delay="150" time="200"/></animation>' +
         ''.join(img(0, k * RH, RW, RH - 1, '0dffffff') for k in range(3)) + '</control>',
         img(0, 0, RW, RH - 1, '18ffffff', vis='Control.HasFocus(9501) + Integer.IsEqual(Container(9500).NumItems,0) + !Container(9500).IsUpdating'),
         '<include content="AG_Scrollbar"><param name="id" value="9580"/><param name="left" value="%d"/><param name="top" value="0"/>'
         '<param name="height" value="%d"/><param name="onleft" value="9500"/></include>' % (IW - 13, RH * N),
         '</control>',
         '<control type="button" id="9501"><left>%d</left><top>%d</top><width>1</width><height>1</height><texturefocus/><texturenofocus/>'
         '<onleft>RunScript(script.aeon.helper,planner,prev)</onleft><onright>RunScript(script.aeon.helper,planner,next)</onright>'
         '<onup>9400</onup><ondown>9500</ondown><onclick>noop</onclick><visible>%s</visible></control>' % (FX + 1, FY + 1 + RY, DAY),
         '</include>',
         '<variable name="FGS_PlSub"><value condition="String.IsEqual(ListItem.Property(kind),album)">$INFO[ListItem.Property(aeon.artist)]</value><value condition="String.IsEmpty(ListItem.TVShowTitle) + !String.IsEmpty(ListItem.Property(aeon.releasetext))">$INFO[ListItem.Property(aeon.releasetext)]</value><value condition="!String.IsEmpty(ListItem.TVShowTitle)">$INFO[ListItem.Title]</value><value>$LOCALIZE[20338]</value></variable>',
         '<variable name="FGS_PlCode"><value condition="!String.IsEmpty(ListItem.TVShowTitle)">$VAR[Aeon_EpCode]</value><value>$INFO[ListItem.Year]</value></variable>',
         '<variable name="FGS_PlRight"><value condition="!String.IsEmpty(ListItem.Property(network))">[UPPERCASE]$INFO[ListItem.Property(network)][/UPPERCASE]</value><value>$VAR[Aeon_Pl_Kind]</value></variable>']
    put_block('Includes_FGSWin.xml', 'plannerday', '\t' + '\n\t\t'.join(d))

    # ---- Week: seven connected columns, the shows as cells of 120
    lists = re.findall(r'<control type="list" id="951(\d)">(.*?)<itemlayout', wk, re.S)
    assert len(lists) == 7
    def wcell(w, col):
        return (img(0, RH - 1, w, 1) +
                img(16, 14, 96, 54, 'ffffffff', '$VAR[Aeon_Pl_Thumb]', extra='<aspectratio>scale</aspectratio>') +
                lab(124, 12, w - 136, 30, '$VAR[FGS_PlCode]', 'hm_small_20_bold', col) +
                lab(124, 40, w - 136, 26, '$VAR[FGS_PlRight]', 'hm_cap_14', '80ffffff') +
                lab(16, 74, w - 32, 34, '$VAR[Aeon_Pl_Title]', 'hm_small_20_semibold', col))
    w_ = ['<include name="FGS_PlannerWeek">',
          '<control type="group"><left>%d</left><top>%d</top><visible>%s</visible>' % (FX + 1, FY + 1 + RY, WEEK)]
    for i, (n, head) in enumerate(lists):
        x = i * dw
        w = dw if i < 6 else IW - 6 * dw
        lid = '951' + n
        nav = re.search(r'<onleft>.*?<onclick>[^<]*</onclick>', head, re.S).group(0)
        content = re.search(r'<content target="videos">\$VAR\[Aeon_Pl_ColPath%d\]</content>' % (i + 1), wk).group(0)
        c = 'Window(Home).Property(aeon.planner.c%d.' % (i + 1)
        w_.append('<control type="group"><left>%d</left><top>0</top>' % x +
                  '<animation effect="fade" start="100" end="45" time="0" condition="!String.IsEmpty(%spast)) + !Skin.HasSetting(aeon.planner.past)">Conditional</animation>' % c +
                '<animation effect="fade" start="100" end="75" time="0" condition="!String.IsEmpty(%spast)) + Skin.HasSetting(aeon.planner.past)">Conditional</animation>' % c +
                  (img(0, 0, 1, RH * N) if i else '') +
                  lab(16, 0, w - 32, 60, '$ADDON[skin.aeon.fuse 32528]', 'hm_small_20', '66ffffff',
                      vis='String.IsEqual(%scount),0) + String.IsEmpty(Window(Home).Property(aeon.planner.busy)) + !Container(%s).IsUpdating' % (c, lid)) +
                  '<control type="list" id="%s"><left>%d</left><top>0</top><width>%d</width><height>%d</height>'
                  '<animation effect="fade" start="100" end="0" time="150" condition="Container(%s).IsUpdating">Conditional</animation>'
                  '<orientation>vertical</orientation><scrolltime tween="cubic" easing="out">200</scrolltime>%s'
                  '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s%s</focusedlayout>%s</control>'
                  % (lid, 1 if i else 0, w - (1 if i else 0), RH * N, lid, nav, w - 1, RH, wcell(w - 1, 'e6ffffff'),
                     w - 1, RH, focusbar(w - 1, RH, lid), wcell(w - 1, 'ffffffff'), content) + '</control>')
    w_.append('</control></include>')
    put_block('Includes_FGSWin.xml', 'plannerweek', '\t' + '\n\t\t'.join(w_))

    # ---- the window: pick the style's parts at load
    w = read('Custom_1168_Planner.xml')
    reps = [('<include condition="Skin.HasSetting(aeon.fglass)">FG_PlannerTop</include>',
             '<include condition="$EXP[FGS]">FGS_PlannerTop</include>\n\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_PlannerTop</include>'),
            ('<include condition="Skin.HasSetting(aeon.fglass)">FG_PlannerWeek</include>',
             '<include condition="$EXP[FGS]">FGS_PlannerWeek</include>\n\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_PlannerWeek</include>'),
            ('<include content="FG_ScrollPill" condition="Skin.HasSetting(aeon.fglass)"><param name="sid" value="9580"/>',
             '<include content="FG_ScrollPill" condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]"><param name="sid" value="9580"/>')]
    for a, b in reps:
        if a in w:
            w = w.replace(a, b)
    a = '\t\t<!-- ============================================================ Day -->'
    b = '\t\t<include condition="$EXP[FGS]">FGS_PlannerWeek</include>'
    if a in w:
        i, j = w.index(a), w.index(b)
        body = w[i:j]
        put_block('Includes_FGSWin.xml', 'plannerday_classic', '\t<include name="Planner_DayClassic">\n%s\t</include>' % body)
        w = w[:i] + '\t\t<include condition="$EXP[FGS]">FGS_PlannerDay</include>\n\t\t<include condition="!$EXP[FGS]">Planner_DayClassic</include>\n\n' + w[j:]
    write('Custom_1168_Planner.xml', w)


def channels():
    """T-B: the channel list as a grid column over the picture, a second column with now / next for the focused channel"""
    LX, TY, LW, H = 0, 290, 700, 771
    DX, DW = 700, 600
    RH, N = 100, 7
    RW = LW - 1 - 20
    o = ['<include name="FGS_ChOSD">',
         img(LX, TY, LW + DW, H, 'db090a0d'),
         '<control type="group"><left>%d</left><top>%d</top><include content="FGS_LineFrame"><param name="w" value="%d"/><param name="h" value="%d"/></include></control>' % (LX, TY, LW, H),
         '<control type="group"><left>%d</left><top>%d</top><include content="FGS_LineFrame"><param name="w" value="%d"/><param name="h" value="%d"/></include></control>' % (DX, TY, DW, H),
         '<control type="group"><left>%d</left><top>%d</top>' % (LX + 1, TY + 1),
         '<control type="button" id="30"><left>0</left><top>0</top><width>%d</width><height>69</height>'
         '<label>[UPPERCASE]$INFO[VideoPlayer.ChannelGroup]$INFO[Container(11).NumItems,  ·  ,][/UPPERCASE]</label>'
         '<font>hm_cap_16</font><textoffsetx>60</textoffsetx><aligny>center</aligny><textcolor>a6ffffff</textcolor><focusedcolor>ffffffff</focusedcolor>'
         '<texturenofocus/><texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>'
         '<onleft>PreviousChannelGroup</onleft><onright>NextChannelGroup</onright><onclick>SetProperty(aeon.press,30,home)</onclick>'
         '<onclick>NextChannelGroup</onclick><onup>noop</onup><ondown>11</ondown><include>FGS_RowAnim</include></control>' % (LW - 2),
         img(26, 25, 18, 18, 'a6ffffff', 'aeon/icons/chevron_right.png', extra='<aspectratio>keep</aspectratio>').replace('<texture colordiffuse="a6ffffff">', '<texture colordiffuse="a6ffffff" flipx="true">'),
         img(LW - 2 - 44, 25, 18, 18, 'a6ffffff', 'aeon/icons/chevron_right.png', extra='<aspectratio>keep</aspectratio>'),
         img(0, 69, LW - 2, 1)]

    def crow(col):
        return (img(0, RH - 1, RW, 1) +
                lab(0, 0, 64, RH, '$INFO[ListItem.ChannelNumberLabel]', 'num_22', '99ffffff', 'right') +
                img(80, 18, 64, 64, 'ffffffff', '$INFO[ListItem.Icon]', extra='<aspectratio>keep</aspectratio>') +
                lab(168, 18, RW - 190, 32, '[UPPERCASE]$INFO[ListItem.ChannelName][/UPPERCASE]', 'hm_small_20_bold', col) +
                lab(168, 52, RW - 190, 30, '$INFO[ListItem.Title]', 'hm_small_20', '9effffff'))
    o.append('<control type="list" id="11"><left>0</left><top>70</top><width>%d</width><height>%d</height>'
             '<onup>30</onup><ondown>11</ondown><onleft>PreviousChannelGroup</onleft><onright>60</onright>'
             '<pagecontrol>60</pagecontrol><scrolltime tween="cubic" easing="out">200</scrolltime>'
             '<itemlayout width="%d" height="%d">%s</itemlayout><focusedlayout width="%d" height="%d">%s%s</focusedlayout></control>'
             % (RW, RH * N, RW, RH, crow('e6ffffff'), RW, RH, focusbar(RW, RH, 11), crow('ffffffff')))
    o.append('<include content="AG_Scrollbar"><param name="id" value="60"/><param name="left" value="%d"/><param name="top" value="70"/>'
             '<param name="height" value="%d"/><param name="onleft" value="11"/><param name="onright" value="noop"/></include>' % (LW - 2 - 13, H - 71))
    o.append('</control>')
    # now / next for the focused channel
    L = 'Container(11).ListItem.'
    d = ['<control type="group"><left>%d</left><top>%d</top>' % (DX + 1, TY + 1),
         lab(24, 12, DW - 48, 30, '[UPPERCASE]$LOCALIZE[19030]$INFO[%sStartTime,  ·  ,]$INFO[%sEndTime, – ,][/UPPERCASE]' % (L, L), 'hm_cap_16', '80ffffff'),
         '<control type="textbox"><left>24</left><top>46</top><width>%d</width><height>84</height><font>hm_ui_28_semibold</font>'
         '<textcolor>ffffffff</textcolor><label>$INFO[%sTitle]</label></control>' % (DW - 48, L),
         img(24, 146, DW - 72, 6, '33ffffff'),
         '<control type="progress"><left>24</left><top>146</top><width>%d</width><height>6</height><texturebg colordiffuse="00ffffff">common/white.png</texturebg>'
         '<midtexture colordiffuse="fg_mark">common/white.png</midtexture><info>%sProgress</info></control>' % (DW - 72, L),
         '<control type="textbox"><left>24</left><top>170</top><width>%d</width><height>76</height><font>hm_small_20</font>'
         '<textcolor>a6ffffff</textcolor><label>$INFO[%sPlot]</label></control>' % (DW - 48, L),
         img(0, 260, DW - 2, 1),
         lab(24, 274, DW - 48, 30, '[UPPERCASE]$LOCALIZE[19031]$INFO[%sNextStartTime,  ·  ,][/UPPERCASE]' % L, 'hm_cap_16', '80ffffff',
             vis='!String.IsEmpty(%sNextTitle)' % L),
         lab(24, 306, DW - 48, 44, '$INFO[%sNextTitle]' % L, 'hm_ui_24_semibold', 'ffffffff'),
         img(0, 380, DW - 2, 1, vis='!String.IsEmpty(%sNextTitle)' % L),
         '<control type="textbox"><left>24</left><top>396</top><width>%d</width><height>340</height><font>hm_small_20</font>'
         '<textcolor>8cffffff</textcolor><label>$INFO[%sNextPlot]</label></control>' % (DW - 48, L),
         '</control>']
    o += d
    o.append('</include>')
    put_block('Includes_FGSWin.xml', 'channels', '\t' + '\n\t\t'.join(o))
    w = read('DialogPVRChannelsOSD.xml')
    old = '<include condition="Skin.HasSetting(aeon.fglass)">FG_ChOSD</include>'
    new = ('<include condition="$EXP[FGS]">FGS_ChOSD</include>\n'
           '\t\t<include condition="Skin.HasSetting(aeon.fglass) + !$EXP[FGS]">FG_ChOSD</include>')
    if old in w:
        write('DialogPVRChannelsOSD.xml', w.replace(old, new))


if __name__ == '__main__':
    add_strings()
    search()
    rule()
    guidesearch()
    chapters()
    planner()
    channels()
    print('fgslast: search written')
