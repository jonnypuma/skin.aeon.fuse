"""0.57.1 musicfacts (user, 2026-12-06, "fix them all" on the info panel rule boards): the album blocks of the music
views say the same thing as the Album list (532): the artist as the kicker, the album, year · tracks · length · genres.
- View 513 (an artist's albums): its album card gets the artist as the kicker (songs keep the album there).
- Song list 533: the album's facts line "2000 · 11 tracks · 41 min · Rock" (was "2000 · Rock"); the length from
  helper 0.3.135 (aeon.alb.len for the folder in aeon.alb.path), the tracks are the list's own count.
New variables FG_M_513Kicker, FG_M_533Tracks, FG_M_533Len. Repeatable."""
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
VARS = '''	<variable name="FG_M_513Kicker">
		<value condition="Container.Content(songs)">$INFO[ListItem.Album]</value>
		<value>$VAR[FG_M_ArtistName]</value>
	</variable>
	<variable name="FG_M_533Tracks">
		<value condition="Integer.IsEqual(Container(533).NumItems,1)">  ·  1 $ADDON[skin.aeon.fuse 32308]</value>
		<value condition="Integer.IsGreater(Container(533).NumItems,1)">$INFO[Container(533).NumItems,  ·  , $ADDON[skin.aeon.fuse 32309]]</value>
	</variable>
	<variable name="FG_M_533Len">
		<value condition="String.IsEqual(Window(Home).Property(aeon.alb.path),Container.FolderPath)">$INFO[Window(Home).Property(aeon.alb.len),  ·  ,]</value>
	</variable>
'''


def main():
    s = open(F, encoding='utf-8').read()
    if 'FG_M_513Kicker' in s:
        print('already done')
        return
    a = s.index('\t<variable name="FG_M_Meta">')
    s = s[:a] + VARS + s[a:]
    # 513: the kicker for albums too
    a = s.index('<include name="FG_V513_View">')
    b = s.index('\n\t</include>', a)
    t = s[a:b]
    old = ('<label>[UPPERCASE]$INFO[ListItem.Album][/UPPERCASE]</label><visible>Container.Content(songs)</visible>')
    assert t.count(old) == 1, t.count(old)
    t = t.replace(old, '<label>[UPPERCASE]$VAR[FG_M_513Kicker][/UPPERCASE]</label><visible>Container.Content(songs) | Container.Content(albums)</visible>')
    s = s[:a] + t + s[b:]
    # 533: year · tracks · length · genres
    a = s.index('<include name="FG_V533_View">')
    b = s.index('\n\t</include>', a)
    t = s[a:b]
    old = '<label>$INFO[ListItem.Year]$INFO[ListItem.Genre,  ·  ,]</label>'
    assert t.count(old) == 1, t.count(old)
    t = t.replace(old, '<label>$INFO[ListItem.Year]$VAR[FG_M_533Tracks]$VAR[FG_M_533Len]$INFO[ListItem.Genre,  ·  ,]</label>')
    s = s[:a] + t + s[b:]
    open(F, 'w', encoding='utf-8', newline='').write(s)
    print('ok')


if __name__ == '__main__':
    main()
