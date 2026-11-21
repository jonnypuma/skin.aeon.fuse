# -*- coding: utf-8 -*-
"""0.56.56 the text viewer waits behind the start-up splash like the yes / no dialog (user: "the coreelec update summary
modal appears on top of the splash screen, is it possible to keep it in the background?"). CoreELEC's update summary
is a text viewer (window 10147). While Aeon_SplHold is true the viewer slides below the screen, the guard 9990 holds
the focus (OK or Back ends the splash), and the splash shows "<heading> · waits until loading is done" (32644); when
the splash ends (Timers.xml aeonsplashfin) the focus goes back to the viewer's button 1000. Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')
GUARD = ('\t\t<!-- 0.56.56 splashtv: the guard while the viewer is held: OK or Back ends the splash -->\n'
         '\t\t<control type="button" id="9990"><left>0</left><top>0</top><width>1</width><height>1</height><label></label>'
         '<texturefocus></texturefocus><texturenofocus></texturenofocus><onup>noop</onup><ondown>noop</ondown>'
         '<onleft>noop</onleft><onright>noop</onright><onclick>ClearProperty(aeon.splash,home)</onclick>'
         '<onclick>SetFocus(1000)</onclick><onback>ClearProperty(aeon.splash,home)</onback><onback>SetFocus(1000)</onback></control>\n')
TOAST = ('\t\t<!-- 0.56.56 splashtv: the note on the splash: the viewer\'s heading, "waits until loading is done" -->\n'
         '\t\t<control type="group">\n'
         '\t\t\t<visible>$EXP[Aeon_SplHold]</visible>\n'
         '\t\t\t<animation type="Visible" condition="!Skin.HasSetting(aeon.reducemotion)"><effect type="fade" start="0" end="100" time="300"/><effect type="slide" start="0,24" end="0,0" time="300" tween="cubic" easing="out"/></animation>\n'
         '\t\t\t<control type="grouplist">\n'
         '\t\t\t\t<left>0</left><top>880</top><width>1920</width><height>64</height><orientation>horizontal</orientation><align>center</align><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords>\n'
         '\t\t\t\t<control type="button"><width min="200" max="1500">auto</width><height>64</height><label>$INFO[Control.GetLabel(1),[B],[/B]  ·  ]$ADDON[skin.aeon.fuse 32644]</label><font>hm_ui_22</font><textcolor>f2ffffff</textcolor><disabledcolor>f2ffffff</disabledcolor><align>center</align><aligny>center</aligny><textoffsetx>32</textoffsetx><enable>false</enable><texturenofocus border="32" colordiffuse="e61a1b20">fg/r32.png</texturenofocus><texturefocus border="32" colordiffuse="e61a1b20">fg/r32.png</texturefocus></control>\n'
         '\t\t\t</control>\n'
         '\t\t</control>\n')


def main():
    p = os.path.join(D, 'DialogTextViewer.xml')
    s = io.open(p, encoding='utf-8').read()
    if 'splashtv' not in s:
        old = ('\t<controls>\n\t\t<include condition="!$EXP[FGS]">TV_Classic</include>\n'
               '\t\t<include condition="$EXP[FGS]">FGS_TextViewer3</include><!-- 0.56.53 fgstextviewer -->\n\t</controls>')
        if old not in s:
            raise SystemExit('splashtv: DialogTextViewer.xml changed, controls block not found')
        new = ('\t<!-- 0.56.56 splashtv: a viewer held back by the splash opens on the guard button -->\n'
               '\t<onload condition="$EXP[Aeon_SplHold]">SetFocus(9990)</onload>\n'
               '\t<controls>\n\t\t<control type="group">\n'
               '\t\t\t<!-- 0.56.56 splashtv: while the start-up splash is up the viewer waits below the screen -->\n'
               '\t\t\t<animation effect="slide" end="0,4000" time="0" condition="$EXP[Aeon_SplHold]">Conditional</animation>\n'
               '\t\t\t<include condition="!$EXP[FGS]">TV_Classic</include>\n'
               '\t\t\t<include condition="$EXP[FGS]">FGS_TextViewer3</include><!-- 0.56.53 fgstextviewer -->\n'
               '\t\t</control>\n' + GUARD + TOAST + '\t</controls>')
        s = s.replace(old, new, 1)
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        print('splashtv: DialogTextViewer.xml')
    p = os.path.join(D, 'Timers.xml')
    s = io.open(p, encoding='utf-8').read()
    line = '<onstart condition="Window.IsActive(textviewer)">SetFocus(1000)</onstart>'
    if line not in s:
        anchor = '<onstart condition="Control.HasFocus(9990)">SetFocus(10)</onstart>'
        s = s.replace(anchor, line + '\n\t\t' + anchor, 1)
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        print('splashtv: Timers.xml')


if __name__ == '__main__':
    main()
