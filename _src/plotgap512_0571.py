"""0.57.1 plotgap512 (box shots 2026-12-06): Season list combined (512), a season in focus: the plot started 10 px
under "0 of 8 episodes watched", and while it scrolls its cut top line touched the status line. A 6 px spacer before
the plot (with the column's 10 px item gap: 26 px). Repeatable."""
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
OLD = '<control type="textbox"><width>664</width><height>180</height>'
SP = '<control type="image"><!-- plotgap512 --><width>10</width><height>6</height><texture></texture></control>'


def main():
    s = open(F, encoding='utf-8').read()
    a = s.index('<include name="FG_V512_View">')
    b = s.index('\n\t</include>', a)
    t = s[a:b]
    if '<!-- plotgap512 -->' in t:
        print('already done')
        return
    i = t.index('<label>$VAR[FG_SPlot_512]</label>')
    k = t.rindex('<control type="textbox">', 0, i)
    assert t[k:k + len(OLD)] == OLD, t[k:k + 120]
    t = t[:k] + SP + t[k:]
    open(F, 'w', encoding='utf-8', newline='').write(s[:a] + t + s[b:])
    print('ok')


if __name__ == '__main__':
    main()
