"""Upper deck station dimensions, straight tool approaches and tip sensitivity in parked S30."""
from review import load, bb, cq, np, emit
from pathlib import Path
import sys


def bore(q, x, y, diameter, low):
    # Select complete circular surfaces by their axis, diameter and lower Z.
    results = []
    for f in q.Faces():
        if f.geomType() != 'CYLINDER':
            continue
        a, b, c, d, e, h = bb(f)
        if max(abs((a+d)/2-x), abs((b+e)/2-y), abs(d-a-diameter),
               abs(e-b-diameter), abs(c-low)) < .001:
            results.append((round(c, 5), round(h, 5)))
    assert len(results) == 1, (x, y, diameter, low, results)
    return results[0]


def contacts(parts, shape):
    b = bb(shape)
    results = []
    for k, (q, a) in parts.items():
        if min(np.minimum(a[3:], b[3:]) - np.maximum(a[:3], b[:3])) <= 0:
            continue
        common = sum(abs(u.Volume()) for u in q.intersect(shape).Solids())
        if common > 1e-5:
            results.append(k)
    return '|'.join(results) or '-'


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    body, head, _ = load()
    parts = {k: (q, bb(q)) for k, (q, _) in (body | head).items()}
    deck = head['L_base'][0]
    results = []
    for side in (-1, 1):
        root = 'U24_neck' + str(side)
        plate = body[root][0]
        for end, y in [(-1, -136), (1, 138)]:
            for size, radius, suffix, offset, length, pitch in [
                    (8, 3, '_M8x18', 62, 18, 1.25), (5, 2.5, '_backup_M5x16', 49, 16, .8)]:
                x = side * offset
                ident = root + str(end) + suffix
                screw = body[ident][0]
                bearing = bb(deck)[5]
                top = bb(screw)[5]
                lo, hi = bore(screw, x, y, size, bearing-length)
                pl, ph = bore(plate, x, y, size, 865)
                assert abs(hi-bearing) < .001
                if size == 8:
                    pocket = 12.5 if x > 0 else 11.9
                    extra = .8 if x < 0 and y > 0 else 0.
                    if extra:
                        # Two semicircles on a 1.6 mm center separation, long axis Y.
                        for j in [-1, 1]:
                            aim = [x-5.95, y+j*.8+min(j*5.95, 0), 875,
                                   x+5.95, y+j*.8+max(j*5.95, 0), 880.4]
                            assert any(np.max(abs(bb(f)-aim)) < .001 for f in deck.Faces()
                                       if f.geomType() == 'CYLINDER')
                    else:
                        assert bore(deck, x, y, pocket, 875) == (875, 880.4)
                    assert bore(deck, x, y, 9.9, 880.4) == (880.4, 883)
                    assert bore(plate, x, y, 10.6, 875) == (875, 879.1)
                    assert bore(plate, x, y, 8.5, 875) == (875, 879.5)
                else:
                    assert bore(deck, x, y, 6.6, 875) == (875, 883)
                gross = min(hi, ph) - max(lo, pl)
                shaft = cq.Solid.makeCylinder(radius, 80, (x, y, top+.05))
                below = cq.Solid.makeCylinder(size/2., 1., (x, y, pl-1.))
                results.append(dict(fastener=ident, x=x, y=y, tip_Z=lo, seat_Z=hi,
                                    plain_gauge_overlap_mm=gross, coarse_pitch_mm=pitch,
                                    gross_pitches=gross/pitch, tip_inset_mm=lo-pl, tool_diameter=radius*2,
                                    pilot_radial_mm=round((pocket-10.6)/2, 3) if size == 8 else '',
                                    extra_along_y=extra if size == 8 else '',
                                    approach_obstructions=contacts(parts, shaft),
                                    one_mm_beyond_plate_hits=contacts(parts, below)))
                print(results[-1], flush=True)
    emit(out/'mount.csv', results)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
