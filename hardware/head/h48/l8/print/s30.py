"""Screen S30's selected L3 print rows against the alternative C7B native compound."""
import argparse
import csv
import io
import tempfile
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from build import HERE, FIELDS, cq, native, sha

if not __debug__:
    raise RuntimeError('Run Python without optimization')
ROOT = HERE.parents[4]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--write', action='store_true', help='Replace s30.csv')
args = parser.parse_args()


def canonical(body, file):
    body.exportStl(str(file), tolerance=.026, angularTolerance=.09, relative=False,
                   parallel=False)
    triangles = np.frombuffer(file.read_bytes()[84:], dtype=FIELDS)['tri']
    # Preserve winding and multiplicity, ignore index order and cyclic start.
    turns = np.concatenate([np.roll(triangles, i, axis=1) for i in range(3)])
    values = turns.reshape(-1, 9)
    return values[np.lexsort(values.T[::-1])]


def table(path):
    with (ROOT/path).open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def run():
    plates = table('print/index.csv')
    original = table('cad/parts.csv')
    current = native()
    with ZipFile(ROOT/'cad/assembly.zip') as z:
        solids = cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(solids) == len(original) == 2033
    assert sum(r['revision'] == 'L3' for r in original) == 776
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        for p in plates:
            i = int(p['position']) - 1
            r = original[i]
            ident = p['id']
            assert r['id'] == ident
            if r['revision'] != 'L3':
                continue
            with ZipFile(ROOT/'print'/p['archive']) as z:
                assert sha(z.read(p['member'])) == p['plate_sha256']
            row = dict(id=ident, module=r['module'], s30_position=i+1,
                       c7b_position='', native_mesh='ABSENT', delta_mm3='', s30_triangles='',
                       c7b_triangles='', s30_only_mm3='', c7b_only_mm3='')
            if ident in current:
                s = solids[i]
                t = current[ident][1]
                assert abs(s.Volume() - float(r['volume_mm3'])) < .001
                path = Path(tmp) / 'check.stl'
                before, after = canonical(s, path), canonical(t, path)
                same = np.array_equal(before, after)
                row.update(s30_triangles=len(before)//3, c7b_triangles=len(after)//3)
                if not same:
                    for key, x, y in [('s30_only_mm3', s, t), ('c7b_only_mm3', t, s)]:
                        delta = x.cut(y)
                        assert delta.isValid()
                        row[key] = f'{sum(abs(d.Volume()) for d in delta.Solids()):.8f}'
                row.update(c7b_position=list(current).index(ident)+1,
                           native_mesh='MATCH' if same else 'DIFFERENT',
                           delta_mm3=f'{t.Volume() - s.Volume():.8f}')
            out.append(row)
            print(ident, row['native_mesh'])
    assert len(out) == 19
    result = io.StringIO()
    table_out = csv.DictWriter(result, fieldnames=out[0], lineterminator='\n')
    table_out.writeheader()
    table_out.writerows(out)
    dest = HERE / 's30.csv'
    data = result.getvalue().encode()
    if args.write:
        dest.write_bytes(data)
    assert dest.read_bytes() == data
    print('S30 to C7B', len(out), 'L3 rows,',
          sum(r['native_mesh']=='MATCH' for r in out), 'matching native meshes')


if __name__ == '__main__':
    run()
