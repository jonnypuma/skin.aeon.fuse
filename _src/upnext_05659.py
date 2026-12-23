# -*- coding: utf-8 -*-
"""0.56.59 upnext: the skin's Up next card (Skippy's next episode prompt, dialog 1174) in every look; it was Fused
Glass only (fg_upnext.py, 0.52.5), Aeon and Aeon Glass kept Skippy's own popup. The user, 2026-11-29: "Yes, build both".
- The gate (Home / VideoFullScreen onloads, the watchers 1175 / 1176, the Skippy row's onclick) loses
  Skin.HasSetting(aeon.fglass): the skin's skip button setting alone hands the prompt to the skin.
- 1174 picks its card at window load (include conditions): UN_CardFG = fg_upnext.py's card (Fused Glass and Fusion,
  unchanged), UN_CardAeon = Aeon, UN_CardAG = Aeon Glass.
- Aeon / Aeon Glass card, hard edges, 700 x 252 at 1120,756 (right edge 1820 like the skip button, bottom 1008 like
  Fused Glass), three 72-ish bands flush: head 72 (kick UP NEXT + countdown, the bar on its foot), body 108 (the
  episode picture 192 x 108 flush left, show and title 24 px in), foot 72 (Play / Close as two flush cells).
  Aeon: palette box (x_panel, head in the box accent), focus = white bar + dark ink.
  Aeon Glass: frosted panel (Aeon_Glass), darker head and foot strips, focus = the frosted rectangle + white text.
- The bar: Kodi's progress control cannot read a window property, so as in Fused Glass a frame picture per per cent
  or per frame (421, while Skippy runs smoothly), ...r sets for Skippy's popup countdown; control 30 is drawn clear.
- Help string 31959 loses "In Fused Glass" in all languages.
- 0.59.0 (the user, 2026-12-22: "match it"): Fusion has its own card, UN_CardFGS = UN_CardFG with Fusion's focus bar
  (fgs_bar_fr.png, tinted by FGS_FocusTint) and square resting buttons, like the rating card. Two includes, because a
  button texture takes no $VAR.
Run after fg_upnext.py (it rewrites 1174) and before press_0582.py (it adds the press effect to the buttons). Repeatable."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', '1080i')
LANG = os.path.join(HERE, '..', 'language')
MARK = '0.56.59 upnext'
P = 'Window(Home).Property(Skippy.%s)'
CD = 'Addon.SettingBool(service.skippy,next_episode_popup_countdown)'
SMOOTH = 'String.IsEqual(%s,true)' % (P % 'NextEpisode.SmoothProgress')
W, H = 700, 252
X0, Y0 = 1120, 756
HEAD, BODY, FOOT = 72, 108, 72


def rd(n):
    return io.open(os.path.join(D, n), encoding='utf-8').read()


def wr(n, s):
    io.open(os.path.join(D, n), 'w', encoding='utf-8', newline='').write(s)


def img(x, y, w, h, col, tex='common/white.png', extra=''):
    return ('<control type="image"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><texture colordiffuse="%s">%s</texture>%s</control>'
            % (x, y, w, h, col, tex, extra))


def lab(x, y, w, h, text, font, col, align='left', extra=''):
    return ('<control type="label"><left>%d</left><top>%d</top><width>%d</width><height>%d</height><align>%s</align><aligny>center</aligny>'
            '<font>%s</font><textcolor>%s</textcolor><label>%s</label>%s</control>' % (x, y, w, h, align, font, col, text, extra))


def button(bid, x, label, close, ag, left, right):
    act = 'next_episode_close' if close else 'next_episode_play'
    hide = 'SetProperty(aeon.un.hidden,$INFO[Player.FilenameAndPath],home)'
    if ag:
        tex = ('<texturefocus colordiffuse="ffffffff">common/aeon_row_glass.png</texturefocus><texturenofocus />'
               '<textcolor>ccffffff</textcolor><focusedcolor>ffffffff</focusedcolor>')
    else:
        tex = ('<texturefocus colordiffuse="aeon_white">common/white.png</texturefocus><texturenofocus colordiffuse="x_raised">common/white.png</texturenofocus>'
               '<textcolor>f0ffffff</textcolor><focusedcolor>aeon_onbar</focusedcolor>')
    return ('<control type="button" id="%d"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>'
            '<label>[UPPERCASE]$INFO[%s][/UPPERCASE]</label><font>pl_cap_20</font><align>center</align><aligny>center</aligny>%s'
            '<onclick>%s</onclick><onclick>RunScript(service.skippy,%s)</onclick><onclick>Dialog.Close(1174,true)</onclick>'
            '<onback>%s</onback><onback>RunScript(service.skippy,next_episode_close)</onback><onback>Dialog.Close(1174,true)</onback>'
            '<onleft>%s</onleft><onright>%s</onright><onup>noop</onup><ondown>noop</ondown></control>'
            % (bid, x, HEAD + BODY, W // 2, FOOT, P % ('NextEpisode.CloseLabel' if close else 'NextEpisode.PlayLabel'), tex,
               hide, act, hide, left, right))


def card(ag):
    name = 'UN_CardAG' if ag else 'UN_CardAeon'
    head_col = '50000000' if ag else '$VAR[Aeon_BoxAccent]'
    foot_col = '38000000' if ag else 'x_deep'
    track = '33ffffff' if ag else '40000000'
    o = ['\t<!-- %s: the Up next card, %s -->\n\t<include name="%s">' % (MARK, 'Aeon Glass' if ag else 'Aeon', name),
         '<control type="group"><left>%d</left><top>%d</top><width>%d</width><height>%d</height>' % (X0, Y0, W, H),
         '<animation type="WindowOpen" condition="!Skin.HasSetting(aeon.reducemotion)"><effect type="slide" start="140,0" end="0,0" time="300" tween="cubic" easing="out"/><effect type="fade" start="0" end="100" time="200"/></animation>',
         '<animation type="WindowClose"><effect type="fade" start="100" end="0" time="200"/></animation>',
         '<control type="group"><left>0</left><top>0</top><width>%d</width><height>%d</height><include>AG_Card</include></control>' % (W, H),
         # head: kick + countdown, the bar on its foot
         img(0, 0, W, HEAD, head_col),
         lab(24, 0, 440, HEAD - 6, '[UPPERCASE]$INFO[%s][/UPPERCASE]' % (P % 'NextEpisode.Heading'), 'pl_cap_20', 'ffffffff'),
         lab(W - 24 - 200, 0, 200, HEAD - 6, '$INFO[%s]' % (P % 'NextEpisode.Countdown'), 'pl_small_20_semibold', 'ccffffff', 'right'),
         # the bar (Kodi's progress control cannot read a window property): the track + a frame picture as in Fused Glass;
         # control 30 stays for Skippy to drive, drawn clear
         img(0, HEAD - 6, W, 6, '$VAR[UN_A_Track]'),
         img(0, HEAD - 6, W, 6, 'aeon_white', '$VAR[UN_A_BarTex]'),
         ('<control type="progress" id="30"><left>0</left><top>%d</top><width>%d</width><height>6</height>'
          '<texturebg colordiffuse="00ffffff">common/white.png</texturebg><midtexture colordiffuse="00ffffff">common/white.png</midtexture></control>'
          % (HEAD - 6, W)),
         # body: picture flush left, show + title
         img(0, HEAD, 192, BODY, 'ff000000'),
         ('<control type="image"><left>0</left><top>%d</top><width>192</width><height>%d</height><aspectratio>scale</aspectratio>'
          '<texture background="true">$VAR[FG_UN_Thumb]</texture></control>' % (HEAD, BODY)),
         lab(216, HEAD + 14, W - 216 - 24, 30, '[UPPERCASE]$VAR[FG_UN_Show][/UPPERCASE]', 'pl_cap_16', 'a8ffffff'),
         lab(216, HEAD + 44, W - 216 - 24, 48, '$VAR[FG_UN_Title]', 'pl_ui_24_bold', 'ffffffff', extra='<scroll>true</scroll>'),
         # foot: Play / Close as two flush cells
         img(0, HEAD + BODY, W, FOOT, foot_col),
         button(11, 0, 'play', False, ag, 12, 12),
         button(12, W // 2, 'close', True, ag, 11, 11),
         img(W // 2, HEAD + BODY, 1, FOOT, '30ffffff' if ag else 'x_line'),
         '</control>',
         '\t</include>\n']
    return '\n'.join(o), track


def fusion_card(fg):
    """the Fused Glass card with Fusion's focus bar on its two buttons"""
    for a, b in (('<focusedcolor>fg_ink</focusedcolor>', '<focusedcolor>ffffffff</focusedcolor>'),
                 ('<texturefocus border="24" colordiffuse="ffffffff">fg/r24.png</texturefocus>',
                  '<texturefocus border="20" colordiffuse="$VAR[FGS_FocusTint]">fg/fgs_bar_fr.png</texturefocus>'),
                 ('<texturenofocus border="24" colordiffuse="24ffffff">fg/r24.png</texturenofocus>',
                  '<texturenofocus colordiffuse="24ffffff">common/white.png</texturenofocus>')):
        assert fg.count(a) == 2, (fg.count(a), a)
        fg = fg.replace(a, b)
    return fg


def includes():
    s = rd('Custom_1174_UpNext.xml')
    a = s.index('<controls>') + len('<controls>')
    b = s.index('</controls>')
    inner = s[a:b]
    if 'UN_CardFG' not in inner:
        fg = inner.strip('\n')
    else:
        fg = None
    inc_path = 'Includes_UpNext.xml'
    full = os.path.join(D, inc_path)
    old = io.open(full, encoding='utf-8').read() if os.path.exists(full) else ''
    if fg is None:
        m = re.search(r'<include name="UN_CardFG">\n(.*?)\n\t</include>', old, re.S)
        fg = m.group(1)
    aeon, track_a = card(False)
    ag, track_g = card(True)
    sm, fr, pr = P % 'NextEpisode.SmoothProgress', P % 'NextEpisode.Frame', P % 'NextEpisode.Progress'
    bar = ('\t<variable name="UN_A_Track"><value condition="$EXP[Aeon_VGlass]">%s</value><value>%s</value></variable>\n'
           '\t<variable name="UN_A_BarTex">\n'
           '\t\t<value condition="String.IsEqual(%s,true) + %s">aeon/unbarfr/$INFO[%s].png</value>\n'
           '\t\t<value condition="String.IsEqual(%s,true)">aeon/unbarf/$INFO[%s].png</value>\n'
           '\t\t<value condition="%s">aeon/unbarr/$INFO[%s].png</value>\n'
           '\t\t<value>aeon/unbar/$INFO[%s].png</value>\n\t</variable>\n'
           % (track_g, track_a, sm, CD, fr, sm, fr, CD, pr, pr))
    out = ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- GENERATED by _src/upnext_05659.py: the Up next cards of dialog 1174, one per look. -->\n<includes>\n'
           '\t<!-- Fused Glass: fg_upnext.py\'s card -->\n\t<include name="UN_CardFG">\n%s\n\t</include>\n'
           '\t<!-- Fusion: the same card with its own focus bar -->\n\t<include name="UN_CardFGS">\n%s\n\t</include>\n%s%s%s</includes>\n'
           % (fg, fusion_card(fg), aeon, ag, bar))
    io.open(full, 'w', encoding='utf-8', newline='').write(out)
    s = (s[:a] + '\n\t\t<include condition="$EXP[Aeon_FGlass] + !$EXP[FGS]">UN_CardFG</include>\n'
         '\t\t<include condition="$EXP[Aeon_FGlass] + $EXP[FGS]">UN_CardFGS</include>\n'
         '\t\t<include condition="$EXP[Aeon_VGlass] + !$EXP[Aeon_FGlass]">UN_CardAG</include>\n'
         '\t\t<include condition="!$EXP[Aeon_VGlass]">UN_CardAeon</include>\n\t' + s[b:])
    wr('Custom_1174_UpNext.xml', s)
    t = rd('Includes.xml')
    if inc_path not in t:
        t = t.replace('</includes>', '\t<include file="%s"/>\n</includes>' % inc_path, 1)
        wr('Includes.xml', t)


def gate():
    n = 0
    for f in ('Home.xml', 'VideoFullScreen.xml', 'Custom_1175_UpNextOpen.xml', 'Custom_1176_UpNextClose.xml'):
        s = rd(f)
        t = s.replace('[Skin.HasSetting(aeon.skippy.button) + Skin.HasSetting(aeon.fglass)]', 'Skin.HasSetting(aeon.skippy.button)')
        t = t.replace('Skin.HasSetting(aeon.skippy.button) + Skin.HasSetting(aeon.fglass)', 'Skin.HasSetting(aeon.skippy.button)')
        n += s != t
        if s != t:
            wr(f, t)
    s = rd('SkinSettings.xml')
    t = s.replace('<onclick condition="![Skin.HasSetting(aeon.skippy.button)] + Skin.HasSetting(aeon.fglass)">SetProperty(Skippy.SkinNextEpisode,true,home)</onclick>',
                  '<onclick condition="![Skin.HasSetting(aeon.skippy.button)]">SetProperty(Skippy.SkinNextEpisode,true,home)</onclick>')
    if t != s:
        wr('SkinSettings.xml', t)
        n += 1
    return n


HELP = {
    'en_gb': ("In Fused Glass, Up next at the end of an episode is the skin's too.", "Up next at the end of an episode is the skin's too."),
    'cs_cz': ('Ve Fused Glass je i výzva Další díl na konci epizody ve vzhledu.', 'I výzva Další díl na konci epizody je ve vzhledu.'),
    'da_dk': ("I Fused Glass er Næste afsnit ved slutningen af et afsnit også skin'ets.", "Næste afsnit ved slutningen af et afsnit er også skin'ets."),
    'de_de': ('In Fused Glass kommt auch „Als Nächstes“ am Ende einer Folge vom Skin.', 'Auch „Als Nächstes“ am Ende einer Folge kommt vom Skin.'),
    'el_gr': ('Στο Fused Glass, και το «Επόμενο» στο τέλος ενός επεισοδίου είναι του κελύφους.', 'Και το «Επόμενο» στο τέλος ενός επεισοδίου είναι του κελύφους.'),
    'es_es': ('En Fused Glass, el aviso de siguiente episodio al final también es de la skin.', 'El aviso de siguiente episodio al final también es de la skin.'),
    'fi_fi': ('Fused Glassissa myös jakson lopun Seuraavaksi-kehote on ulkoasun oma.', 'Myös jakson lopun Seuraavaksi-kehote on ulkoasun oma.'),
    'fr_fr': ("Dans Fused Glass, l'invite « À suivre » en fin d'épisode est aussi celle du skin.", "L'invite « À suivre » en fin d'épisode est aussi celle du skin."),
    'hu_hu': ('A Fused Glass témában az epizód végi Következő ablak is a felületé.', 'Az epizód végi Következő ablak is a felületé.'),
    'it_it': ("In Fused Glass anche l'avviso Prossimo episodio a fine puntata è della skin.", "Anche l'avviso Prossimo episodio a fine puntata è della skin."),
    'ja_jp': (' Fused Glass では、エピソード終了時の「次のエピソード」もスキンのデザインになります。', 'エピソード終了時の「次のエピソード」もスキンのデザインになります。'),
    'ko_kr': ('Fused Glass에서는 에피소드 끝의 다음 에피소드 안내도 스킨 모양으로 표시합니다.', '에피소드 끝의 다음 에피소드 안내도 스킨 모양으로 표시합니다.'),
    'nb_no': ('I Fused Glass er også Neste-meldingen på slutten av en episode draktens.', 'Neste-meldingen på slutten av en episode er også draktens.'),
    'nl_nl': ('In Fused Glass komt ook Hierna aan het eind van een aflevering van de skin.', 'Ook Hierna aan het eind van een aflevering komt van de skin.'),
    'pl_pl': ('W Fused Glass także monit Następny odcinek na końcu odcinka jest w stylu skórki.', 'Także monit Następny odcinek na końcu odcinka jest w stylu skórki.'),
    'pt_br': ('No Fused Glass, o aviso de próximo episódio no fim também é da skin.', 'O aviso de próximo episódio no fim também é da skin.'),
    'pt_pt': ('No Fused Glass, o aviso de próximo episódio no fim também é do skin.', 'O aviso de próximo episódio no fim também é do skin.'),
    'ru_ru': ('В Fused Glass подсказка «Далее» в конце серии тоже в стиле скина.', 'Подсказка «Далее» в конце серии тоже в стиле скина.'),
    'sv_se': ('I Fused Glass är även Nästa-frågan i slutet av ett avsnitt skalets.', 'Även Nästa-frågan i slutet av ett avsnitt är skalets.'),
    'tr_tr': ("Fused Glass'ta bölüm sonundaki Sıradaki uyarısı da kaplamanındır.", 'Bölüm sonundaki Sıradaki uyarısı da kaplamanındır.'),
    'uk_ua': ('У Fused Glass підказка «Далі» наприкінці серії теж у стилі оболонки.', 'Підказка «Далі» наприкінці серії теж у стилі оболонки.'),
    'zh_cn': (' 在 Fused Glass 中，剧集结尾的“下一集”提示也使用皮肤风格。', '剧集结尾的“下一集”提示也使用皮肤风格。'),
    'zh_tw': (' 在 Fused Glass 中，劇集結尾的「下一集」提示也使用面板風格。', '劇集結尾的「下一集」提示也使用面板風格。')}


def help_text():
    done = 0
    for d in sorted(os.listdir(LANG)):
        code = d.replace('resource.language.', '')
        p = os.path.join(LANG, d, 'strings.po')
        s = io.open(p, encoding='utf-8').read()
        a = s.index('msgctxt "#31959"')
        b = s.index('\n\n', a) if '\n\n' in s[a:] else len(s)
        blk = s[a:b]
        old, new = HELP[code]
        blk2 = blk.replace(HELP['en_gb'][0], HELP['en_gb'][1])     # the msgid
        if old in blk2 or blk2 != blk:
            blk2 = blk2.replace(old, new)
            s = s[:a] + blk2 + s[b:]
            io.open(p, 'w', encoding='utf-8', newline='').write(s)
            done += 1
        elif new not in blk:
            print('  help not found', code)
    return done


def bar_frames():
    """media/aeon/unbarf/0..420 and unbar/0..100: a 700 x 1 hard-edged bar filled that far (stretched to 6 px), and the
    same numbered the other way round (...r) for a countdown, as fg_upnext.bar_frames"""
    import shutil
    from PIL import Image
    for name, n in (('unbarf', 421), ('unbar', 101)):
        d = os.path.join(HERE, '..', 'media', 'aeon', name)
        os.makedirs(d, exist_ok=True)
        for k in range(n):
            fill = round(W * k / (n - 1))
            im = Image.new('RGBA', (W, 1), (255, 255, 255, 0))
            if fill:
                im.paste((255, 255, 255, 255), (0, 0, fill, 1))
            im.save(os.path.join(d, '%d.png' % k), optimize=True)
        r = d + 'r'
        os.makedirs(r, exist_ok=True)
        for k in range(n):
            shutil.copyfile(os.path.join(d, '%d.png' % (n - 1 - k)), os.path.join(r, '%d.png' % k))


if __name__ == '__main__':
    if not os.path.exists(os.path.join(HERE, '..', 'media', 'aeon', 'unbarfr', '420.png')):
        bar_frames()
    includes()
    print('gate files', gate(), 'help', help_text())
