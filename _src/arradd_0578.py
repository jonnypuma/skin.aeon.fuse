# -*- coding: utf-8 -*-
"""0.57.8 / helper 0.3.143: add films to Radarr and shows to Sonarr.

1. Person page (Custom_1180_Person.xml): OK on a title of the wall (not in the library) runs
   RunScript(script.aeon.helper,arradd,add,<movie|tv>,<tmdb>): "Add movie?" / "Add TV show?", then the add and search.
2. Skin settings > Context menu: a fifth row (9691) for the helper's fifth item, Add movie / Add TV show (two context
   items: Add movie in the film library, Add TV show in the TV show library, each once that app is set up). Its state
   says "Needs Radarr or Sonarr" (dimmed, not hidden) while neither app has an address and key. The page note
   becomes 32921 (32364 + a sentence on the new item) and moves down a row.
3. The $VARs / $EXPs of the page learn 'arradd' (places 1-5) and slot 5.

Run after _src/person_0576.py (it writes Custom_1180_Person.xml) and _src/homeedit_05653.py. Repeatable."""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.path.join(HERE, '..', '1080i')
MARK = '<!-- 0.57.8 arradd -->'


def rd(name):
    return io.open(os.path.join(XML, name), encoding='utf-8', newline='').read()


def wr(name, text):
    io.open(os.path.join(XML, name), 'w', encoding='utf-8', newline='').write(text)


def once(text, old, new, what):
    assert text.count(old) == 1, (what, text.count(old))
    return text.replace(old, new)


def person():
    name = 'Custom_1180_Person.xml'
    t = rd(name)
    # the title goes last (a title with commas arrives split; the helper joins the rest): its "No results found" names it
    click = ('<onclick>RunScript(script.aeon.helper,arradd,add,$INFO[ListItem.Property(aeon.pp.kind)],'
             '$INFO[ListItem.Property(aeon.pp.tmdb)],$INFO[ListItem.Label])</onclick>')
    if click in t:
        return 0
    t = re.sub(r'<onclick>RunScript\(script\.aeon\.helper,arradd,add,[^<]*</onclick>', '', t)
    i = t.index('<control type="panel" id="5201">')
    j = t.index('<content>$VAR[PP_SrcWall]</content>', i)
    wr(name, t[:j] + click + t[j:])
    return 1


def settings_page():
    name = 'SkinSettings.xml'
    t = rd(name)
    if 'id="9691"' in t:
        return 0
    start = t.rindex('\t\t\t<control type="group">\n\t\t\t\t<top>401</top>', 0, t.index('<control type="button" id="9675">'))
    end = t.index('\t\t\t<control type="textbox"><left>0</left><top>491</top>', start)
    row4 = t[start:end]
    assert 'id="9675"' in row4 and row4.count('<control type="group">') == 1
    row5 = row4.replace('9675', '9691').replace('<top>401</top>', '<top>471</top>')
    row5 = once(row5, '<onup>9674</onup><ondown>9672</ondown>', '<onup>9675</onup><ondown>9672</ondown>', 'row5 nav')
    row5 = once(row5, 'SetProperty(aeon.ctxslot,4,home)', 'SetProperty(aeon.ctxslot,5,home)', 'row5 slot')
    row5 = row5.replace('Aeon_CtxName4', 'Aeon_CtxName5').replace('Aeon_CtxState4', 'Aeon_CtxState5')
    row5 = row5.replace('>4    $VAR', '>5    $VAR')
    row5 = row5.replace('\t\t\t\t<top>471</top>', '\t\t\t\t<top>471</top>' + MARK, 1)
    row4 = once(row4, '<onup>9674</onup><ondown>9672</ondown>', '<onup>9674</onup><ondown>9691</ondown>', 'row4 nav')
    t = t[:start] + row4 + row5 + t[end:]
    t = once(t, '<onup>9675</onup><ondown>9673</ondown>', '<onup>9691</onup><ondown>9673</ondown>', 'row1 nav')
    t = once(t, '<control type="textbox"><left>0</left><top>491</top><width>860</width><height>120</height><font>st_small_20</font>'
                '<textcolor>66ffffff</textcolor><label>$ADDON[skin.aeon.fuse 32364]</label></control>',
             '<control type="textbox"><left>0</left><top>561</top><width>860</width><height>120</height><font>st_small_20</font>'
             '<textcolor>66ffffff</textcolor><label>$ADDON[skin.aeon.fuse 32921]</label></control>', 'note')
    back = '<onback condition="String.IsEqual(Window(Home).Property(aeon.ctxrow),9675)">9675</onback>'
    assert t.count(back) == 3, t.count(back)
    t = t.replace(back, back + '<onback condition="String.IsEqual(Window(Home).Property(aeon.ctxrow),9691)">9691</onback>')
    last = 'String.IsEqual(Window(Home).Property(aeon.ctxslot),4)'
    assert t.count(last) == 3, t.count(last)          # Move down: dimmed on the last place
    t = t.replace(last, 'String.IsEqual(Window(Home).Property(aeon.ctxslot),5)')
    t = once(t, '<!-- Context menu: the four context items of script.aeon.helper, in the order Kodi shows them (aeon.ctx.pos1-4) -->',
             '<!-- Context menu: the five context items of script.aeon.helper, in the order Kodi shows them (aeon.ctx.pos1-5; '
             'the fifth, Add movie / Add TV show, came in 0.57.8: row 9691) -->', 'comment')
    wr(name, t)
    return 1


def at(n, action):
    """Place n holds this action (as resources/lib/ctxmenu.at_place in the helper)."""
    defaults = ('refresh', 'update', 'clean', 'shot', 'arradd')
    cond = 'String.IsEqual(Skin.String(aeon.ctx.pos%d),%s)' % (n, action)
    if defaults[n - 1] == action:
        cond = '[%s | String.IsEmpty(Skin.String(aeon.ctx.pos%d))]' % (cond, 1 if n <= 4 else n)
    return cond


ON = {'refresh': 'Skin.HasSetting(aeon.ctx.refresh)', 'update': 'Skin.HasSetting(aeon.ctx.update)',
      'clean': 'Skin.HasSetting(aeon.ctx.clean)', 'shot': '!Skin.HasSetting(aeon.ctx.noshot)',
      'arradd': '!Skin.HasSetting(aeon.ctx.noarr)'}
LABEL = {'refresh': '$ADDON[skin.aeon.fuse 32233]', 'update': '$LOCALIZE[653]', 'clean': '$LOCALIZE[14247]',
         'shot': '$ADDON[skin.aeon.fuse 32234]', 'arradd': '$ADDON[skin.aeon.fuse 32920]'}
ORDER = ('refresh', 'update', 'clean', 'shot', 'arradd')
NOARR = ('[String.IsEmpty(Addon.SettingStr(script.aeon.helper,radarr_url)) | String.IsEmpty(Addon.SettingStr(script.aeon.helper,radarr_key))] + '
         '[String.IsEmpty(Addon.SettingStr(script.aeon.helper,sonarr_url)) | String.IsEmpty(Addon.SettingStr(script.aeon.helper,sonarr_key))]')


def variables():
    name = 'Includes_Aeon_Sub.xml'
    t = rd(name)
    if 'Aeon_CtxName5' in t:
        return 0
    start = t.index('\t<variable name="Aeon_CtxName1">')
    end = t.index('\t<!-- Skin settings > Motion, memory, reset: memory hand-back', start)
    old = t[start:end]
    assert old.count('<variable name="Aeon_CtxToggleLabel">') == 1 and old.count('<expression name="Aeon_CtxOn4">') == 1
    out = ['\t' + MARK + ' the Context menu page: five places (aeon.ctx.pos1-5); a place whose string is empty holds its default item\n']
    for n in range(1, 6):
        out.append('\t<variable name="Aeon_CtxName%d">\n' % n)
        for action in ORDER:
            out.append('\t\t<value condition="%s">%s</value>\n' % (at(n, action), LABEL[action]))
        out.append('\t</variable>\n')
        out.append('\t<variable name="Aeon_CtxState%d">\n' % n)
        out.append('\t\t<value condition="%s + $EXP[Aeon_CtxOn%d] + $EXP[Aeon_CtxArrNone]">$ADDON[skin.aeon.fuse 32922]</value>\n'
                   % (at(n, 'arradd'), n))
        out.append('\t\t<value condition="$EXP[Aeon_CtxOn%d]">$LOCALIZE[31547]</value>\n' % n)
        out.append('\t\t<value>$LOCALIZE[31072]</value>\n')
        out.append('\t</variable>\n')
    out.append('\t<variable name="Aeon_CtxSelName">\n')
    for n in range(1, 6):
        out.append('\t\t<value condition="String.IsEqual(Window(Home).Property(aeon.ctxslot),%d)">$VAR[Aeon_CtxName%d]</value>\n' % (n, n))
    out.append('\t</variable>\n')
    for n in range(1, 6):
        out.append('\t<expression name="Aeon_CtxOn%d">%s</expression>\n'
                   % (n, ' | '.join('[%s + %s]' % (at(n, a), ON[a]) for a in ORDER)))
    out.append('\t<expression name="Aeon_CtxArrNone">%s</expression>\n' % NOARR)
    out.append('\t<variable name="Aeon_CtxToggleLabel">\n')
    for n in range(1, 6):
        out.append('\t\t<value condition="String.IsEqual(Window(Home).Property(aeon.ctxslot),%d) + $EXP[Aeon_CtxOn%d]">'
                   '$ADDON[skin.aeon.fuse 32235]</value>\n' % (n, n))
    out.append('\t\t<value>$ADDON[skin.aeon.fuse 32236]</value>\n')
    out.append('\t</variable>\n')
    wr(name, t[:start] + ''.join(out) + t[end:])
    return 1


def help_text():
    name = 'Includes_Settings.xml'
    t = rd(name)
    if 'Control.HasFocus(9691)' in t:
        return 0
    old = '\t\t<value condition="Control.HasFocus(9675)">$ADDON[skin.aeon.fuse 32326]</value>\n'
    t = once(t, old, old + '\t\t<value condition="Control.HasFocus(9691)">$ADDON[skin.aeon.fuse 32326]</value>\n', 'help')
    wr(name, t)
    return 1


def sel_name():
    """'Selected item:' in the right column is 260 px wide: the long Add movie / Add TV show scrolls instead of '…'."""
    name = 'SkinSettings.xml'
    t = rd(name)
    old = '<font>st_ui_24_bold</font><textcolor>ffffffff</textcolor><label>$VAR[Aeon_CtxSelName]</label>'
    if old not in t:
        return 0
    t = once(t, old, '<font>st_ui_24_bold</font><textcolor>ffffffff</textcolor><scroll>true</scroll><label>$VAR[Aeon_CtxSelName]</label>', 'selname')
    wr(name, t)
    return 1


def main():
    print('person page %d, settings page %d, variables %d, help %d, selected name %d'
          % (person(), settings_page(), variables(), help_text(), sel_name()))


if __name__ == '__main__':
    main()
