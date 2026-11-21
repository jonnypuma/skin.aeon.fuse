# -*- coding: utf-8 -*-
"""0.56.56 a yes / no dialog held back by the start-up splash (CoreELEC's update prompt) had no focused button once
the splash ended by itself (user: "none was in focus so i could not choose no"). The splash timer's
Control.HasFocus(9990) is read against the main window, never the dialog: it now asks Window.IsActive(yesnodialog) and
puts the focus on No (10). And if the guard 9990 still has the focus after the splash, any arrow goes to No. Repeatable."""
import io
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i')


def rw(name, old, new):
    p = os.path.join(D, name)
    s = io.open(p, encoding='utf-8').read()
    if new in s:
        return
    if old not in s:
        raise SystemExit('splashyesno: anchor in %s' % name)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
    print('splashyesno:', name)


def main():
    rw('Timers.xml', '<onstart condition="Control.HasFocus(9990)">SetFocus(10)</onstart>',
       '<onstart condition="Window.IsActive(yesnodialog)">SetFocus(10)</onstart><!-- 0.56.56 splashyesno -->')
    nav = ''.join('<on%s condition="$EXP[Aeon_SplHold]">noop</on%s><on%s condition="!$EXP[Aeon_SplHold]">10</on%s>' % (d, d, d, d)
                  for d in ('up', 'down', 'left', 'right'))
    rw('DialogConfirm.xml', '<onup>noop</onup><ondown>noop</ondown><onleft>noop</onleft><onright>noop</onright>', nav)


if __name__ == '__main__':
    main()
