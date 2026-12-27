# SPDX-License-Identifier: MIT
"""S65 static gauge. Pass the folder containing capture.step. CadQuery 2.7."""
from pathlib import Path
from hashlib import sha256
from math import pi, degrees, atan2, acos, hypot
import io
import re
import sys

import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader


def require(ok, label):
    if not ok:
        raise ValueError(label)


def volume(a, b):
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    require(op.IsDone(), "common failed")
    return sum(abs(s.Volume()) for s in cq.Shape.cast(op.Shape()).Solids())


folder = Path(sys.argv[1])
if (folder / "exchange").is_dir():
    folder /= "exchange"
raw = (folder / "capture.step").read_bytes()
digest = "17d670f18506ca346bd3c0ceb00c1e7efde308cc3b5a6f1baa3b214c24d2e269"
require(len(raw) == 828934 and sha256(raw).hexdigest() == digest, "review changed file")
s = raw.decode("ascii")
require(re.fullmatch(r"[A-Za-z0-9 #$'()*,+.\-:;=_{}\n]+", s), "character set")
require(s.startswith("ISO-10303-21;\nHEADER;") and s.count("\nDATA;\n") == 1
        and s.endswith("ENDSEC;\nEND-ISO-10303-21;\n"), "exchange boundary")
require(list(map(int, re.findall(r"#(\d+)\s*=", s))) == list(range(1, 15942)), "records")
rd = STEPControl_Reader()
require(rd.ReadStream("capture.step", io.BytesIO(raw)) == IFSelect_RetDone, "STEP read")
require(rd.TransferRoots() > 0, "STEP transfer")
parts = cq.Shape.cast(rd.OneShape()).Solids()
require(len(parts) == 31 and all(p.isValid() for p in parts), "validity")
require(all(f.geomType() in {"PLANE", "CYLINDER"} for p in parts for f in p.Faces()), "faces")
require(abs(sum(p.Volume() for p in parts)-215931.606252) < 0.001, "solid volumes")
# S64 grip25 occurrence 6 is the unmodified output plate. Dimensions in mm.
require(abs(13093.862599 - 2*pi*2.25**2*5.6 - parts[0].Volume()) < 0.001, "plate")
print("S65 capture 31 valid solids, 15941 records,", digest)

# Recover the liner coordinate system. Undo yaw about the pin, then roll about X.
def local(p):
    return p.rotate((84, 0, 0), (84, 0, 1), -60).rotate((0, 0, 0), (1, 0, 0), -30)


bar = local(parts[30])
liners = [local(parts[i]) for i in (20, 25)]
require(abs(bar.Volume()-120*pi*12.5**2) < 0.001, "lever")
require(all(abs(x.distance(bar)-0.5) < 1e-5 for x in liners), "radial gap")
require(all(abs(x.BoundingBox().ylen-20) < 1e-4 for x in liners), "liner length")
# On the outer edge, r/cos(a) + half_length*tan(a) = bore radius.
limit = degrees(acos(12.5/hypot(13, 10))-atan2(10, 13))
require(2.775 < limit < 2.8, "tangency")
print(f"centered gap 0.500 mm, rigid tilt tangency {limit:.4f} deg")
for angle, offset, target, tol in [(2.775, 0, 0, 1e-7), (2.8, 0, 0.000561, 0.00005),
                                  (3, 0, 0.171785, 0.0002), (0, 1, 77.31257, 0.001)]:
    probe = bar.rotate((0, 0, 0), (1, 0, 0), angle).translate((offset, 0, 0))
    hit = sum(volume(x, probe) for x in liners)
    require(abs(hit-target) < tol, "liner intersection")
    print(f"tilt {angle:g} deg, radial X {offset} mm, liner overlap {hit:.6f} mm3")

# Hold the synthetic lever out of the service check. The first 19 solids form
# the common carrier. No. 13 is the roll lock. Its axis follows yaw.
driver = cq.Solid.makeCylinder(8, 85, (132, 0, 0), (1, 0, 0))
driver = driver.rotate((84, 0, 0), (84, 0, 1), 60)
hits = [i for i, p in enumerate(parts[:30]) if i != 12 and volume(driver, p) > 0.001]
require(hits == [19, 20, 23, 24, 25, 28, 29], "roll approach")
print("roll tool clashes before insert 0, after insert 7. Digital only.")
