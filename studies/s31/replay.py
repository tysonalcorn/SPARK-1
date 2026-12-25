"""Reproduce the rejected S31 design on public S30 inputs. No files are sent to hardware."""
import argparse
import csv
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
WANT = HERE / 'results'
SCRIPTS = ('build', 'fit', 'drawing', 'mass', 'sleeves', 'wheel', 'upper',
           'boundary', 'corridors', 'plates', 'audit')
if not __debug__:
    raise RuntimeError('Run with assertions enabled')


def read(p):
    with p.open() as stream:
        return list(csv.DictReader(stream))


def check(folder, cad):
    def rows(name):
        return read(folder / (name + '.csv'))

    added = rows('add')
    retired = [r for r in rows('changes') if not r['id'].startswith('D31_')]
    assert len(set(r['id'] for r in added)) == len(added) == 84
    assert len(retired) == 59
    assert len(rows('fit')) == 711
    assert sum(r['intrudes']=='YES' for r in rows('fit')) == 10
    assert len({r['test'] for r in rows('tools') if r['intrudes']=='YES'}) == 34
    assert len(rows('boundary')) == 144 and len(rows('floor')) == 12
    assert len(rows('corridors')) == 78 and len(rows('print-review')) == 62
    assert len(rows('budget')) == 18 and len(rows('upper-joint')) == 60
    assert len(rows('access')) == 40
    assert sum(r['study_obstruction']=='YES' for r in rows('access')) == 0
    listed = read(HERE / 'catalog.csv')
    for r in added:
        assert sum(bool(re.fullmatch(s['id_full_match'], r['id'])) for s in listed) == 1
    assert math.isclose(sum(float(r['historical_USD'] or 0) for r in listed), 916.90)
    with zipfile.ZipFile(folder / 'Direct.zip') as z:
        assert sorted(z.namelist()) == ['Direct.brep','Direct.step','add.csv']
        assert z.read('add.csv') == (folder / 'add.csv').read_bytes()
        if cad:
            import cadquery as cq
            import io
            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / 'Direct.step'
                p.write_bytes(z.read('Direct.step'))
                a = cq.importers.importStep(str(p)).val().Solids()
            b = cq.Shape.importBrep(io.BytesIO(z.read('Direct.brep'))).Solids()
            for seq in (a,b):
                for q,r in zip(seq,added,strict=True):
                    box = q.BoundingBox()
                    dims = (box.xmin,box.ymin,box.zmin,box.xmax,box.ymax,box.zmax)
                    assert q.isValid() and abs(q.Volume() - float(r['mm3'])) < .002
                    assert max(abs(v-float(t)) for v,t in zip(dims,r['bounds'].split(),strict=True)) < .002
    print('84 changes checked in both CAD formats' if cad else '84 register entries checked')
    print('Conflicts reproduced in archived results. Study remains on hold.')


def compare(out):
    assert {f.name for f in out.iterdir()} == {f.name for f in WANT.iterdir()}
    for expected in sorted(WANT.glob('*.csv')):
        actual = out / expected.name
        for i,(r,s) in enumerate(zip(read(expected),read(actual),strict=True)):
            assert r.keys()==s.keys()
            for key,value in r.items():
                if value != s[key]:
                    try:
                        ok=math.isclose(float(value),float(s[key]),rel_tol=1e-7,abs_tol=1e-5)
                    except ValueError:
                        ok=False
                    assert ok,(expected.name,i,key,value,s[key])
    print('Compared',len(list(WANT.glob('*.csv'))),'tables with the published study')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cad',action='store_true',help='reimport both archived solids files')
    parser.add_argument('--rebuild',type=Path,metavar='NEW_FOLDER',help='replay in a new folder and compare CSVs')
    args=parser.parse_args()
    check(WANT,args.cad)
    if args.rebuild:
        out=args.rebuild.resolve()
        if out.is_relative_to(HERE.parents[1]):
            parser.error('Choose a new output path outside the checkout')
        out.mkdir(parents=True,exist_ok=False)
        with tempfile.TemporaryDirectory() as mpl:
            env=dict(os.environ,S31_OUT=str(out),MPLCONFIGDIR=mpl,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
            for name in SCRIPTS:
                print('Rebuilding',name,flush=True)
                subprocess.run([sys.executable,'-B',str(HERE/(name+'.py'))],env=env,cwd=HERE,check=True)
        check(out,True)
        compare(out)


if __name__ == '__main__':
    main()
