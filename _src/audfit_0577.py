# -*- coding: utf-8 -*-
"""0.57.7 the audio chip of the Fused Glass rows fits its text (user, 2026-12-08: "fit the AAC 2.0 chip the same way",
after the version chip, verfit_0577.py).

The chip (List 510, Low list 527, Episode combined 538) had one fixed 124 px slot for every text. Its text is
$VAR[FG_EcAudio]: a codec name plus a channel layout, both from a fixed list (the codec strings 31446/31447/31561/31562/
31631 read the same in all 22 languages), so every text the chip can show is known:
  TrueHD Atmos, DD+ Atmos (no channels), then DD / TrueHD / DD+ Atmos (e-ac-3) / DD+ / DTS:X / DTS-HD MA / DTS-HD HRA /
  DTS / AAC / PCM / MP3 / flac / opus / vorbis / mp2 / alac / wmav2 / wmapro plus " 7.1", " 6.1", " 5.1", " 2.1", " 2.0", " 1.0" or
  nothing.
Each codec class mirrors the order of FG_EcAudio and VidInfo_AudioCodec (FG_AuX_<n>: that class and no earlier one).
Every codec + channels text is measured as it is drawn (mixed case: TrueHD, AAC; Kodi's own ids lower case: flac) in
the chip font of every font set (lb_cap_14, widest wins) with the rule of every row chip (verfit_0577.fit_width). Texts
of one width share a bucket (FG_AuB_<w>: exclusive, since classes and channel counts are). Other codecs keep the 124
chip (!$EXP[FG_AuKnown]).
This file is the codec table; chipfit_0577.py fits the chips (all of the row: resolution, HDR, audio, aspect,
certification). Running this file runs chipfit."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hdrw_0571 as h  # noqa: E402
import verfit_0577 as vf  # noqa: E402

F = h.F
MARK = ' 0.57.7 audfit '   # 0.57.7 before chipfit: its copies are taken out by chipfit's undo
OLD = 124
A = 'ListItem.AudioCodec'


def sw(v):
    return 'String.StartsWith(%s,%s)' % (A, v)


def eq(v):
    return 'String.IsEqual(%s,%s)' % (A, v)


def ct(v):
    return 'String.Contains(%s,%s)' % (A, v)


# (shown codec, raw condition, with channels) in the order FG_EcAudio / VidInfo_AudioCodec test them
CODECS = (
    ('TrueHD Atmos', '[%s + %s]' % (sw('truehd'), ct('atmos')), False),
    ('DD+ Atmos', '[%s + %s]' % (sw('eac3'), ct('atmos')), False),
    ('DD', '[%s | %s | %s | %s]' % (eq('ac3'), eq('ac-3'), eq('a52'), eq('dolbydigital')), True),
    ('TrueHD', '[%s | %s]' % (eq('truehd'), sw('truehd')), True),
    ('DD+ Atmos', '[%s | [%s + %s]]' % (eq('eac3_ddp_atmos'), sw('e-ac-3'), ct('atmos')), True),
    ('DD+', '[%s | %s | %s | %s]' % (eq('eac3'), eq('e-ac-3'), eq('eac-3'), sw('eac3')), True),
    ('DTS:X', '[%s | [%s + %s] | %s | %s]' % (eq('dtshd_ma_x'), sw('dts'), 'String.EndsWith(%s,x)' % A, eq('dts_x'),
                                              eq('dtshd_ma_x_imax')), True),
    ('DTS-HD MA', '[%s | [%s + %s] | %s]' % (eq('dtshd_ma'), sw('dts-hd'), 'String.EndsWith(%s,ma)' % A, eq('dtsma')), True),
    ('DTS-HD HRA', '[%s | [%s + %s]]' % (eq('dtshd_hra'), sw('dts-hd'), 'String.EndsWith(%s,hra)' % A), True),
    ('DTS', '[%s | %s]' % (sw('dts'), eq('dca')), True),
    ('AAC', '[%s | %s]' % (sw('aac'), sw('he_aac')), True),
    ('PCM', sw('pcm'), True),
    ('MP3', sw('mp3'), True),
    # no name of their own in VidInfo_AudioCodec: Kodi's codec id is shown as it is
    ('flac', eq('flac'), True),
    ('opus', eq('opus'), True),
    ('vorbis', eq('vorbis'), True),
    ('mp2', eq('mp2'), True),
    ('alac', eq('alac'), True),
    ('wmav2', eq('wmav2'), True),
    ('wmapro', eq('wmapro'), True),
)
CH = (('8', ' 7.1'), ('7', ' 6.1'), ('6', ' 5.1'), ('3', ' 2.1'), ('2', ' 2.0'), ('1', ' 1.0'))


def chip_width(text):
    return vf.fit_width(text)


def chan(n):
    return 'Integer.IsEqual(ListItem.AudioChannels,%s)' % n


NOCH = '![%s]' % ' | '.join(chan(n) for n, _ in CH)


def buckets():
    """{width: [(codec index, [channel condition or None for every channel])]} and the measured texts"""
    out, texts = {}, {}
    for k, (name, _, withch) in enumerate(CODECS):
        opts = [(chan(n), name + t) for n, t in CH] + [(NOCH, name)] if withch else [(None, name)]
        per = {}
        for cond, text in opts:
            w = chip_width(text)
            per.setdefault(w, []).append(cond)
            texts.setdefault(w, []).append(text)
        for w, conds in per.items():
            out.setdefault(w, []).append((k, conds if len(conds) < len(opts) else None))
    return out, texts


def expressions(bk):
    lines = []
    for k, (name, raw, _) in enumerate(CODECS):
        lines.append('\t<expression name="FG_AuP_%d">%s</expression><!--%s-->\n'
                     % (k, raw if k == 0 else '$EXP[FG_AuP_%d] | %s' % (k - 1, raw), MARK))
        lines.append('\t<expression name="FG_AuX_%d">%s</expression><!--%s-->\n'
                     % (k, raw if k == 0 else '%s + !$EXP[FG_AuP_%d]' % (raw, k - 1), MARK))
    for w in sorted(bk):
        alts = []
        for k, conds in bk[w]:
            alts.append('$EXP[FG_AuX_%d]' % k if conds is None else '[$EXP[FG_AuX_%d] + [%s]]' % (k, ' | '.join(conds)))
        lines.append('\t<expression name="FG_AuB_%d">%s</expression><!--%s-->\n' % (w, ' | '.join(alts), MARK))
    lines.append('\t<expression name="FG_AuKnown">$EXP[FG_AuP_%d]</expression><!--%s-->\n' % (len(CODECS) - 1, MARK))
    return ''.join(lines)


def main():
    import chipfit_0577
    chipfit_0577.main()


if __name__ == '__main__':
    main()
