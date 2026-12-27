# SPDX-License-Identifier: MIT
"""S68 hand B. Audit sampled kinematics, load screens and ray records. No control."""
import csv
from collections import defaultdict
from cmath import exp
from itertools import combinations
from math import radians, dist, sqrt, isclose
from pathlib import Path
import sys


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(name, count):
    with (Path(sys.argv[1])/name).open(encoding='utf-8-sig') as source:
        data = list(csv.DictReader(source))
    check(len(data) == count and all(r['release'] == '0' for r in data), name)
    return data


def match(a, b):
    check(isclose(float(a), b, abs_tol=1e-7), (a, b))


def speed_bounds(vector, delta, dt):
    # Segment parameter u in [0,1]. Each rotating link contributes i*d*L*exp(i*d*u)/dt.
    # Linear interpolation of squared speed between samples errs by <= max|f''| h²/8.
    vel = [1j*d*v/dt for d, v in zip(delta, vector)]
    curvature = 2*sum(abs(vel[i]*vel[j])*(delta[i]-delta[j])**2
                      for i, j in combinations(range(3), 2))
    n = 128
    peak = max(abs(sum(v*exp(1j*d*k/n) for v, d in zip(vel, delta))) for k in range(n+1))
    return peak, sqrt(peak**2 + curvature/(8*n*n))


bodies = [(int(r['link']), float(r['mass_kg']), complex(float(r['local_x']),float(r['local_z'])))
          for r in read('in/moving.csv', 106)]
routes = defaultdict(list)
for r in read('out/alt_poses.csv', 645):
    task = r['task']
    angles = tuple(float(r[c]) for c in 'SFW')
    q = (angles[0], angles[1]-angles[0], angles[2]-angles[1])
    match(r['elbow'], q[1])
    match(r['wrist'], q[2])
    orientation = [exp(1j*radians(a)) for a in angles]
    tool = 198+17.5j if task.startswith('button') else 181.5
    links = [length*axis for length, axis in zip((315, 305, tool), orientation)]
    nodes = [-12.6+930j]
    for v in links:
        nodes.append(nodes[-1]+v)
    match(r['tool_x'], nodes[3].real)
    match(r['tool_z'], nodes[3].imag)
    match(r['n'], len(routes[task]))
    routes[task].append((r, angles, q, orientation, links, nodes))

check([len(v) for v in routes.values()] == [153, 141, 117, 117, 117], 'path lengths')
print('S68 B: 645 FK poses, 640 segments. Linear absolute angles, no acceleration ramps.')
for task, seq in routes.items():
    elapsed = chord = revised = 0
    hits = []
    bounds = []
    prior_velocity = 0j
    jump = 0.0
    for i, (r, a, q, _, links, nodes) in enumerate(seq):
        if not i:
            match(r['dt_s'], 0)
            match(r['t_s'], 0)
            continue
        prev, prev_a, prev_q, _, start, old = seq[i-1]
        length = abs(nodes[-1]-old[-1])
        chord += length
        dt = max(length/100, abs(float(r['gap'])-float(prev['gap']))*.45/26,
                 max(abs(m-n) for m,n in zip(q,prev_q))/20)
        elapsed += dt
        match(r['dt_s'], dt)
        match(r['t_s'], elapsed)
        delta = [radians(m-n) for m,n in zip(a,prev_a)]
        lo, hi = speed_bounds(start, delta, dt)
        incoming = sum(1j*u*d/dt for u,d in zip(start,delta))
        jump = max(jump, abs(incoming-prior_velocity))
        prior_velocity = sum(1j*u*d/dt for u,d in zip(links,delta))
        check(lo > 100+1e-7 or hi <= 100+1e-7, 'indeterminate speed')
        if lo > 100+1e-7:
            hits.append(i)
        bounds.append((lo, hi, i))
        revised += dt*max(1, hi/100)
    jump = max(jump, abs(prior_velocity))
    peak = max(b[0] for b in bounds)
    idx = next(i for lo, hi, i in bounds if lo >= peak-1e-7)
    top = max(t[1] for t in bounds)
    check(top-peak < .0001, 'peak bracket')
    print(f'{task}: chords {chord:.2f} mm, {elapsed:.5f} s, {len(hits)}/{len(bounds)} >100 mm/s, '
          f'peak {peak:.4f} mm/s near segment ending n={idx}, max velocity jump {jump:.2f} mm/s, speed-only retime {revised:.5f} s')

held = {'grasp','raise','place_over','set','let_go','grip','free_handle_only','return_handle_only','release_key'}
largest = [0.0]*3
for row in read('out/alt_peaks.csv', 12):
    task = row['task']
    demand = [0.0]*3
    for r, _, _, axes, _, nodes in routes[task]:
        stage = r['stage']
        carried = [(k, kg, nodes[k]+axes[k]*com) for k,kg,com in bodies]
        if stage in held:
            carried.append((2,float(row['kg']),nodes[3]-(7j if task=='tray' else 0j)))
        load = float(row['contact_N'])
        for k, origin in enumerate(nodes[:3]):
            moments = [kg*(point-origin) for link,kg,point in carried if link >= k]
            force_arm = 0
            if stage in ('touch','unload'):
                force_arm = abs((nodes[3]-origin).imag)
            elif task=='cable' and stage in held:
                force_arm = abs((nodes[3]-origin).real)
            moment = 9.80665*abs(sum(moments).real) + .30*sum(map(abs,moments)) + load*force_arm
            demand[k] = max(demand[k], moment*1.5/1000)
    for i, field in enumerate(('shoulder','elbow','wrist')):
        match(row[field], demand[i])
        match(row['SEW'[i]+'_margin'], (50,30,5)[i]-demand[i])
        largest[i] = max(largest[i], demand[i])
    if float(row['kg']) == .5 or task == 'cable' and load == 10:
        print(f'{task} {row["kg"]} kg {load:g} N: '+ '/'.join(f'{d:.3f}' for d in demand)+' Nm')
print('12 load screens matched. Independent peak demands', '/'.join(f'{d:.3f}' for d in largest), 'Nm.')

rays = defaultdict(list)
for ray in read('out/alt_sight.csv', 153):
    task, stage = ray['task'], ray['stage']
    check(routes[task][int(ray['n'])][0]['stage'] == stage, 'stage')
    point = tuple(float(ray[c]) for c in 'xyz')
    length = dist(point, (143.6,5,1054.7))
    match(ray['mm'], length)
    check(0 < float(ray['first_distance']) < length, 'hit order')
    visible = ray['first']=='H9_GL_guard_PC' and int(ray['hits'])==1
    rays[task,stage].append((point, visible))
check(len(rays)==17, 'views')
for key, sample in rays.items():
    check(len(sample)==len(set(p for p,v in sample))==9, 'grid')
    task, stage = key
    if stage in ('touch','lower','place_over','seat'):
        middle = tuple(sorted(p[k] for p,v in sample)[4] for k in range(3))
        center = dict(sample)[middle]
        check(not center, 'changed center-ray result')
        print(f'{task} {stage}: guard only {sum(v for p,v in sample)}/9, central ray clear {center}')
print('Ray labels counted, no geometric recast. Digital screens only.')
