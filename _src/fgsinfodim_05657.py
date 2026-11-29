# -*- coding: utf-8 -*-
"""0.56.57 Fusion information page (user: "Cast backdrop strip: fix"; the show's own fanart - Last Samurai Standing's
blade with its strip of pictures - showed through behind the cast photos). The dim that fades in over the backdrop
while Cast / Recommended / Similar / Reviews has focus goes from 69 % (b0) to 90 % (e6): the rows read on any fanart,
a trace of the backdrop stays. The top of the page is unchanged. Repeatable."""
import io
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_VideoInfo.xml')
OLD = ('<texture colordiffuse="b008090c">common/white.png</texture><visible>[Control.HasFocus(50) | Control.HasFocus(9301) | '
       'Control.HasFocus(9302) | Control.HasFocus(9303)]</visible>')
NEW = OLD.replace('b008090c', 'e608090c')


def main():
    s = io.open(P, encoding='utf-8').read()
    if OLD in s:
        io.open(P, 'w', encoding='utf-8', newline='\n').write(s.replace(OLD, NEW, 1))
        print('fgsinfodim: Includes_VideoInfo.xml')


if __name__ == '__main__':
    main()
