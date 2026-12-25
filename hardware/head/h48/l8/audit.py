"""Offline L8 register and evidence checks. Standard library, no CAD kernel needed."""
import csv
import hashlib
import io
from collections import Counter
from decimal import Decimal as dec
from pathlib import Path
from zipfile import ZipFile

D = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Run without -O')


def rows(name, n):
    with (D / name).open(encoding='utf8', newline='') as src:
        records = list(csv.DictReader(src))
    assert len(records) == n and all(None not in r and None not in r.values() for r in records), name
    return records


def sha(content):
    return hashlib.sha256(content).hexdigest()


def integrity():
    paths = []
    for rec in (D / 'SHA256SUMS').read_text().splitlines():
        digest, name = rec.split('  ', 1)
        f = (D / name).resolve()
        assert f.is_relative_to(D) and not (D / name).is_symlink()
        assert sha(f.read_bytes()) == digest, name
        paths.append(name)
    manifest = rows('MANIFEST.csv', len(paths) - 1)
    assert sorted(paths) == sorted(['MANIFEST.csv'] + [r['file'] for r in manifest])
    assert len(set(paths)) == len(paths)
    for r in manifest:
        payload = (D / r['file']).read_bytes()
        assert r['sha256'] == sha(payload) and int(r['bytes']) == len(payload)
    print('Hashed files including manifest', len(paths))


def installed():
    members = rows('native/members.csv', 801)
    mass = {r['id']: dec(r['gram']) for r in members}
    with ZipFile(D / 'native/C7B.zip') as src:
        assert src.testzip() is None
        snapshot = list(csv.DictReader(io.StringIO(src.read('home.csv').decode())))
        assert len(mass) == 801 and list(mass) == src.read('installed.txt').decode().splitlines()
        for i, (r, s) in enumerate(zip(members, snapshot, strict=True), 1):
            assert int(r['index']) == i and (r['id'], r['frame']) == (s['id'], s['frame'])
            assert mass[r['id']] == dec(s['gram'])
    groups = rows('bom/C7B-installed.csv', 236)
    assert len({g['line'] for g in groups}) == len(groups)
    refs = []
    for g in groups:
        ids = g['cad_ids'].split('|')
        assert len(ids) == int(g['solids'])
        assert abs(sum(mass[k] for k in ids) - dec(g['cad_g'])) <= dec('0.000001'), g['line']
        refs.extend(ids)
    assert Counter(refs) == Counter(mass.keys())
    assert sum(int(g['qty']) for g in groups if g['kind'] == 'hardware') == 274
    assert sum(not g['line_amount'] for g in groups) == 205
    positions = rows('review/positions.csv', 2058)
    assert [p['id'] for p in positions[1257:]] == list(mass)
    assert len({p['id'] for p in positions}) == len(positions)
    assert {p['id'] for p in positions[:1257]} == {r['id'] for r in rows('native/body-colors.csv', 1257)}
    placements = rows('bom/placements.csv', 129)
    assert len({(r['board'], r['reference']) for r in placements}) == 129
    assert len({r['installed_id'] for r in placements} & mass.keys()) == 129
    assert Counter(r['board'] for r in placements) == {'D1': 114, 'Privacy13': 15}
    assert Counter(r['scope'] for r in rows('bom/gaps.csv', 31)) == {'gap': 16, 'routing': 15}
    rows('bom/body-audio.csv', 17)
    pitch = sum(mass[r['id']] for r in members if r['frame'] == 'P')
    assert round(pitch, 6) == dec('2262.659019') and round(sum(mass.values()), 6) == dec('4480.023435')
    print('801 occurrences in 236 groups, 129 component references. Head g with reserve',
          round(sum(mass.values()) + 489, 6), 'pitch margin g', round(2450 - (pitch + 169), 6))
    with ZipFile(D / 'print/L8-oriented.zip') as plates:
        for row in rows('print/bindings.csv', 10):
            assert members[int(row['position']) - 1]['id'] == row['id']
            assert sha(plates.read(row['member'])) == row['sha256']
        assert len(plates.namelist()) == 10


def evidence():
    contacts = rows('review/contacts.csv', 118)
    assert all(float(r['mm3']) <= 1e-5 and r['over_threshold'] == '0' for r in contacts)
    arm = rows('review/arm.csv', 4188)
    lows = [min(float(r['separation_lower_mm']) for r in arm if int(r['pitch_bound_deg']) == d)
            for d in range(6)]
    assert lows == [12.1531, 9.2089, 6.2206, 3.1889, 0.1147, 0], lows
    lock = rows('review/restraint.csv', 11)[1]
    assert float(lock['angle']) == .25 and float(lock['yaw_upper_lower_mm3']) > 100
    assert float(lock['pitch_lug_lock_mm3']) > 1.8
    poses = rows('interfaces/gaze.csv', 72)
    for r in poses:
        expected = 0 if int(r['shutter_deg']) == -92 else (131 if int(r['pupil_inset_mm']) == 5 else 153)
        assert int(r['samples']) == 153 and int(r['pass_count']) == expected
    power = rows('interfaces/power.csv', 64)
    cases = [float(r['input_A']) for r in power if (float(r['source_V']), float(r['path_ohm']),
             float(r['efficiency'])) == (20, .15, .85)]
    assert len(cases) == 4 and max(cases) > 5
    trials = rows('service/clearance.csv', 482)
    assert all(int(t['match']) == 1 for t in trials) and sum(t['expect'] == 'block' for t in trials) == 76
    limits = {t['metric']: int(t['minimum_um']) for t in rows('service/tolerances.csv', 6)
              if int(t['cases']) == 1024}
    assert limits == dict(gross=1150, full_form=550, turn_gap=200, setback=1850, guided=1250, axial_freedom=500)
    print('Existing evidence tables consistent. Motion, service and physical release remain blocked.')


if __name__ == '__main__':
    installed()
    evidence()
    integrity()
