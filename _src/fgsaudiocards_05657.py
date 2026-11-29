# -*- coding: utf-8 -*-
"""0.56.57 Fusion OSD audio settings (user's canvas note: "where do we have language select now? there is space to add
the one we had for subtitles with rounded language flags and language text labels? at least one line of it"): one row
of audio stream cards under the audio offset card, the subtitle tab's card (round flag, language, codec and channels
under it), the playing stream ringed like the current subtitle. OK switches to that stream (helper 0.3.129,
RunScript(script.aeon.helper,setaudio,<index>)). The row scrolls sideways when there are more than three. The settings
list moves down one card row on the audio tab only (FGS_OsdAreaAudio). Up from the list reaches the cards, Up from the
cards the tabs. Repeatable."""
import io
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_FGSWin.xml')
MARK = '<!-- 0.56.57 fgsaudiocards -->'
OLD_AREA = ('<include condition="Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaOffset</include>'
            '<include condition="!Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaFull</include>')
NEW_AREA = ('<include condition="Window.IsActive(osdaudiosettings)">FGS_OsdAreaAudio</include>'
            '<include condition="Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaOffset</include>'
            '<include condition="!Window.IsActive(osdaudiosettings) | Window.IsActive(osdsubtitlesettings)">FGS_OsdAreaFull</include>')
OLD_UP = '<onup condition="Window.IsActive(osdaudiosettings)">9101</onup>'
NEW_UP = ('<onup condition="Window.IsActive(osdaudiosettings) + Integer.IsGreater(Container(9311).NumItems,0)">9311</onup>'
          '<onup condition="Window.IsActive(osdaudiosettings) + !Integer.IsGreater(Container(9311).NumItems,0)">9101</onup>')
AREA_DEF = '<include name="FGS_OsdAreaAudio"><top>548</top><height>342</height></include>'


def cards(sub_block):
    """the audio row from the subtitle panel's item layouts"""
    il = re.search(r'<itemlayout width="242" height="103">.*?</itemlayout>', sub_block, re.S).group(0)
    fl = re.search(r'<focusedlayout width="242" height="103">.*?</focusedlayout>', sub_block, re.S).group(0)
    il = il.replace('height="103"', 'height="80"')
    fl = fl.replace('height="103"', 'height="80"').replace('Control.HasFocus(9310)', 'Control.HasFocus(9311)')
    return ('<control type="group">' + MARK + '<visible>Window.IsActive(osdaudiosettings)</visible>'
            '<control type="list" id="9311"><left>1065</left><top>456</top><width>735</width><height>80</height>'
            '<orientation>horizontal</orientation><onup>9101</onup><ondown>5</ondown><onleft>noop</onleft><onright>noop</onright>'
            '<scrolltime tween="cubic" easing="out">200</scrolltime>'
            '<onclick>RunScript(script.aeon.helper,setaudio,$INFO[Container(9311).ListItem.Property(index)])</onclick>'
            + il + fl +
            '<content>plugin://script.aeon.helper/?info=audiostreams&amp;a=$INFO[VideoPlayer.AudioLanguage]$INFO[VideoPlayer.AudioCodec]$INFO[VideoPlayer.AudioChannels]</content>'
            '</control>'
            '<control type="image"><left>1041</left><top>546</top><width>759</width><height>1</height><texture colordiffuse="24ffffff">common/white.png</texture></control>'
            '</control>')


def main():
    s = io.open(P, encoding='utf-8').read()
    if MARK in s:
        return
    i = s.index('<include name="FGS_SettingsPanel">')
    j = s.index('<control type="scrollbar" id="60">', i)
    b = s[i:j]
    for old, new in ((OLD_AREA, NEW_AREA), (OLD_UP, NEW_UP)):
        if b.count(old) != 1:
            raise SystemExit('fgsaudiocards: %d x %r' % (b.count(old), old[:70]))
        b = b.replace(old, new)
    k = b.index('<control type="panel" id="9310">')
    e = b.index('</control>', b.index('</content>', k)) + len('</control>')
    row = cards(b[k:e])
    g = b.index('<control type="grouplist" id="5">')
    b = b[:g] + row + b[g:]
    s = s[:i] + b + s[j:]
    k = s.index('<include name="FGS_OsdAreaOffset">')
    s = s[:k] + AREA_DEF + s[k:]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('fgsaudiocards: Includes_FGSWin.xml')


if __name__ == '__main__':
    main()
