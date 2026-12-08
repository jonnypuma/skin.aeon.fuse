"""0.57.1 sdr527: the Low list (527) SDR chip (added by rowsver_05653 with the List view's colours FG_L_ChipEdge /
FG_L_Ink, which follow list 510's focus) was white on the white focus bar of 527 - a hole between 4K and the audio chip
on the focused row (box shot 2026-12-05). It now takes 527's own FG_L527_ChipEdge / FG_L527_Ink. Repeatable."""
import os
import re

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '1080i', 'Includes_Fused.xml')
s = open(F, encoding='utf-8').read()
a = s.index('<control type="list" id="527">')
d, b = 0, None
for m in re.finditer(r'<control\b|</control>', s[a:]):
    d += -1 if m.group(0) == '</control>' else 1
    if d == 0:
        b = a + m.end()
        break
t = s[a:b]
pat = re.compile(r'(<control type="image">(?:(?!<control).)*?colordiffuse=")\$VAR\[FG_L_ChipEdge\]("(?:(?!<control).)*?</control>'
                 r'<control type="label">(?:(?!<control).)*?<textcolor>)\$VAR\[FG_L_Ink\](</textcolor><selectedcolor>)\$VAR\[FG_L_Ink\]'
                 r'(</selectedcolor><label>SDR</label>)', re.S)
t, n = pat.subn(r'\1$VAR[FG_L527_ChipEdge]\2$VAR[FG_L527_Ink]\3$VAR[FG_L527_Ink]\4', t)
s = s[:a] + t + s[b:]
open(F, 'w', encoding='utf-8', newline='').write(s)
print('SDR chips recoloured', n)
