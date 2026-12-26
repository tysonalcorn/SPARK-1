"""Independent EE41 accounting and contact checks. Python stdlib, SI units."""
import csv
import hashlib
import io
from itertools import product
from math import sqrt
from pathlib import Path
from zipfile import ZipFile

source = Path("inputs/EE41-candidate.zip")
digest = hashlib.sha256(source.read_bytes()).hexdigest()
assert digest == "3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c"
print("EE41", digest)
z = ZipFile(source)


def table(key):
    return list(csv.DictReader(io.StringIO(z.read("hardware/electrical/ee41/" + key + ".csv").decode())))


# Reprice each supplied duration and bus demand from a constant 42 V source.
events = table("mission/events")
for pack, wh in (("N40", 1920), ("N50", 2400), ("N60", 2880)):
    for profile in ("combined", "high"):
        energy = elapsed = 0
        volts, amps = [], []
        for e in events:
            if e["pack"] != pack or e["profile"] != profile or not float(e["seconds"]):
                continue
            power = float(e["bus_W"]) + float(e["reverse_allow_W"])
            v = 21 + sqrt(441 - .35 * power)
            t = float(e["seconds"])
            energy += t * 42 * power / v / 3600
            elapsed += t / 60
            amps.append(power / v)
            if e["state"] in ("lip", "roll", "turn"):
                volts.append(v - 1)
        print(pack, profile, "minutes, Wh, dispatch margin Wh, drive min V, max A",
              *(round(x, 3) for x in (elapsed, energy, .6 * wh - energy, min(volts), max(amps))))

# Independent R100 climb stress on the heavier low-efficiency case.
g, b, R = 9.80665, .238, .100
signs = (-1, 1)
aux = 22 + (71.131765 + 89) / .9
print("At 42 V and 41 V bus floor, allowed total W (.35/.15 ohm)",
      round(41/.35, 3), round(41/.15, 3), "service only", round(aux, 3))
for h, shared in product((.00635, .0127), (True, False)):
    arm, r = sqrt(h * (2*R-h)), R-h
    W = 118.5 * g
    cases = []
    for x, y, zc, k in product((-.038,.038), (.05,.08), (.5,.6), (-.05,.05)):
        front = (.2+x-zc*(.055+h/.4))/(.4+arm)
        n = [W*(f/2 + side*(y/b + twist)/4)
             for f, twist in ((1-front,-k),(front,k)) for side in signs]
        ok = min(n) >= .03*W
        within = True
        trials = []
        for edge in ([None] if shared else [2, 3]):
            drag = [.055*(v if shared else W*(i==edge)) for i,v in enumerate(n)]
            torques = [1.5*(R*d if i < 2 else arm*v+r*d)
                       for i,(v,d) in enumerate(zip(n,drag))]
            ok &= all(t <= 1.5*.8*(r*v-arm*d)
                      for t,v,d in zip(torques[2:], n[2:], drag[2:]))
            currents = [t/(28*.70*16.586*.00706155183) for t in torques]
            heat = .254*1.95*sum(i*i for i in currents)
            output = .06 * (sum(torques[:2])/R + sum(torques[2:])/r)
            drive = 20+(output/.7+heat)/.90
            bus = aux + drive + (drive+12)/40
            within &= bus <= 41/.15
            trials.append((max(torques),max(currents),heat,drive,bus))
        cases.append((ok,within,tuple(map(max, zip(*trials)))))
    worst = tuple(map(max, zip(*(t[-1] for t in cases))))
    print(h, "distributed" if shared else "one edge", "of 16 contact, voltage(.15), both",
          sum(a for a,b1,c in cases), sum(b1 for a,b1,c in cases), sum(a and b1 for a,b1,c in cases),
          "stress Nm A CuW tractionW busW Rmax", *(round(v,5) for v in (*worst,41/worst[-1])))

# Required left and right reactions on descent, with a failed brake free-rolling.
h, y, mu, F = .00635, .080, .35, 22.2
arm, r = sqrt(h*(2*R-h)), R-h
cap = (mu*r-arm)/(r+mu*arm)
print("Front maximum braking force per normal N", round(cap, 6), "critical mu", round(arm/r, 6))
for fault in ("none", "one front", "one rear"):
    for masses in ((76.9,99.16,110), (118.5,)):
        total = support = balanced = 0
        for m,x,zc,k,hand,lost in product(masses,(-.038,.038),(.5,.6),(-.05,.05),
                                          signs, signs if fault != "none" else (0,)):
            total += 1
            W = m*g
            a = .3+.02*g
            need = m*a+F
            moment = need*y + hand*.31*F
            frac = (.2+x+zc*(a/g+h/.4)+.93*F/W)/(.4-arm)
            valid = works = True
            for s in signs:
                front = W*(frac/2+s*(y/b+k)/4)
                rear = W*((1-frac)/2+s*(y/b-k)/4)
                valid &= min(front,rear) >= .03*W
                low = -front*arm/r
                high = (low if lost == s and fault=="one front" else cap*front)
                if lost != s or fault != "one rear":
                    high += mu*rear
                works &= low <= (need+s*moment/b)/2 <= high
            support += valid
            balanced += valid and works
        print(fault, "mass kg", masses, "supported/balanced/total", support, balanced, total)
