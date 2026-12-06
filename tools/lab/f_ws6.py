"""WebShop figures, round 6 (2026-12-06), the last round. BASE = round 5's merge; MERGED is final (f_ws_final.py).

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = the final; NOTES give the reasons.

Round 6 also changed the kit: the red segment's key reads 'Wrong product, though a full match was on page 1' (round 4's
wording; round 5's clean drawing still used the round-1 key). BASE is therefore drawn with the new key as well.
"""
from f_ws_kit import (BUY, FS_TICK, LABEL_BUY, ORACLE, SEL, STACK, SUCCESS_NAME, Svg, T, scale, val_pts)  # noqa: F401
import f_ws2 as R2  # noqa: E402
import f_ws4 as R4  # noqa: E402
import f_ws5 as R5  # noqa: E402

BASE = dict(R5.MERGED)


def curves_aes(W):
    """Polish: the step-0 note 5 px higher. In the page render the teal curve (63-64 % at steps 100-120) ran through the
    end of the desktop note ('... from the base model'); 15 px above the first point it clears the curve and stays under
    the 84 % line's label. Otherwise checked against the rounds' list (wording, key, reference names, phone)."""
    return R5.curves_clean(W, step0_dy=-15)


def curves_inno(W):
    """New idea: the band is named where it is: 'Steps 160–200' at the top of the band, inside it, and the head over the
    late values goes (the values sit at the band's right edge)."""
    narrow = W < 500
    svg = R5.curves_clean(W)
    A = (44, 112, W - 46, 312) if narrow else (46, 78, 384, 308)
    sx = scale(0, 200, A[0], A[2])
    head = 'Steps 160–200'
    svg.parts = [p for p in svg.parts if not (p.startswith('<text') and f'>{head}<' in p and 'class="t-faint"' in p)]
    svg.text((sx(160) + sx(200)) / 2, A[1] + 12, T('160–200' if narrow else head, '160–200' if narrow else '第 160–200 步'),
             cls='t-faint', anchor='middle', size=FS_TICK)
    return svg


def bars_aes(W):
    """Polish: the key with round 4's wording (kit change above); nothing else moves."""
    return R5.bars_clean(W)


def bars_inno(W):
    """New idea for phones: the right-hand text in the desktop's form, '96% × 57%', with the head 'success = buys ×
    matches' under the key, so both widths say the same thing the same way."""
    narrow = W < 500
    if not narrow:
        return R5.bars_clean(W)
    svg = R5.bars_clean(W)
    import re
    out = []
    for p in svg.parts:
        m = re.search(r'>buys (\d+)% · matches (\d+)%<', p)
        if m:
            p = p.replace(m.group(0), f'>{m.group(1)}% × {m.group(2)}%<')
        out.append(p)
    svg.parts = out
    svg.text(W - 20, 62, T('success = buys × matches', '成功率 = 下单 × 符合'), cls='t-muted', anchor='end', size=FS_TICK)
    return svg


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}


MERGED = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
NOTES = {
    'scr-webshop': ('Aesthetic: unchanged after the wording check. Innovative: "Steps 160–200" at the top of the band instead '
                    'of over the values. Final = aesthetic: at the top of the band the name sits on the 84% line, and without '
                    'the head the values at the right edge are no longer labelled as means.'),
    'scr-webshop-buy': ('Aesthetic: the key with round 4\'s wording. Innovative: phones also write "96% × 57%" under a '
                        '"success = buys × matches" head. Final = aesthetic: on a phone the head sits on the first row\'s numbers, '
                        'and "buys 96% · matches 57%" names its numbers where the bare product does not.'),
}
