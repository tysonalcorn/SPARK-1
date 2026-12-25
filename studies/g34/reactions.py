# SPDX-License-Identifier: MIT
"""Stationary, level-floor sensitivity only. No brake or caster is qualified.

SI. +X forward, +Y left, +Z up. Force is the horizontal reaction ON the
robot at the specified point for each trial. A positive angle
rotates the nominal +X approach toward +Y. Door angles vary the force
direction, not the pose of the leaf. No latch, sill, arm dynamics, impact,
slope, motion, vertical finger load, structural compliance or safety rating.

Drive contacts supply all horizontal reaction. Caster normals are hypothetical.
No motor torque, caster scrub, rolling drag or yaw moment at a patch is credited.
"""
import csv
from hashlib import sha256
from itertools import product
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "cad/parts.csv": "a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50",
    "validation/budget.csv": "2fc5e3f1b48e86d33895bf03107023bfacd589d69f439c692dfb269342ff2adb",
    "validation/supported.csv": "586db4e14c04659ccdd3d9db744b39613611c36be79827264c78dd925055a2cf",
    "validation/heels.csv": "25180080122d882c431b239893a15cc43bb4d17225a197a0cfbda27355b3b757",
}


def read(name):
    data = (ROOT / name).read_bytes()
    assert sha256(data).hexdigest() == PINS[name]
    return list(csv.DictReader(data.decode().splitlines()))


def cases():
    for h, force in product((1.067, 1.2192, 1.3716), (2, 5)):
        yield "button", h, force, 0
    for kind, force, angle in product(("push", "pull"), (10, 22.2, 35), range(-45, 46, 15)):
        yield kind, 1.016, force, angle


def grip(left, right, lateral, nl, nr):
    """Smallest common Coulomb coefficient under the assumed normal split.

    Longitudinal forces are fixed by yaw. The remaining two lateral
    capacities must sum to at least the absolute lateral demand.
    """
    def capacity(mu):
        return sum(sqrt(max(0, (mu*n)**2 - q*q)) for q, n in ((left, nl), (right, nr)))
    lo = max(abs(left)/nl, abs(right)/nr)
    hi = max(hypot(left, lateral)/nl, hypot(right, lateral)/nr)
    for _ in range(36):
        mid = (lo + hi) / 2
        if capacity(mid) < abs(lateral):
            lo = mid
        else:
            hi = mid
    assert capacity(hi) + 1e-6 >= abs(lateral)
    return hi


def run(out):
    """Write reactions.csv into an existing directory. Every row is a hold."""
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    bounds = {r["id"]: list(map(float, r["bounds_mm"].split())) for r in read("cad/parts.csv")}

    def mid(name, i):
        b = bounds["G25_" + name]
        return (b[i] + b[i+3]) / 2000

    axle, b, radius = (mid("L_tire", i) for i in range(3))
    c0, w = mid("L_front_stem", 0) - axle, mid("L_front_stem", 1)
    assert (axle, b, radius, w) == (-.008, .236, .0705, .171)
    assert mid("R_tire", 1) == -b and abs(axle - mid("L_back_stem", 0) - c0) < 1e-9
    # Independent structural veto, not the force from the button or door.
    ref = read("validation/heels.csv")[0]
    proof_ratio = 5519 * .073 / (.006 + .017) / 16700
    assert proof_ratio > 1 and abs(proof_ratio - float(ref["vs_10_9_16700_N"])) < .0001
    budget = read("validation/budget.csv")
    supported = {r["tier"]: r for r in read("validation/supported.csv") if float(r["removed_kg"]) == 0}
    rows = []
    for tier, base in (("nom", "nominal"), ("wide", "stress")):
        # G33 sleeve allowance. Only supported mass has a published centroid.
        # Put the entire remaining mass at the axle midpoint for this proxy.
        total, = [float(r["total_kg"]) for r in budget if r["tier"] == tier
                  and r["base"] == base and r["scope"] == "base targets"]
        mass = total + .029
        weight = mass * 9.80665
        upper = supported[tier]
        fraction = float(upper["S30_kg"]) / mass
        x = fraction * (float(upper["x_mm"])/1000 - axle)
        y = fraction * float(upper["y_mm"])/1000
        for kind, h, force, deg in cases():
            sign = 1 if kind == "pull" else -1
            fx, fy = sign*force*cos(radians(deg)), sign*force*sin(radians(deg))
            transverse = -.2775 if kind == "button" else -.263
            yaw = (.450 - axle)*fy - transverse*fx
            left, right = (-fx + yaw/b)/2, (-fx - yaw/b)/2
            assert abs(left+right+fx) < 1e-9 and abs(yaw+b*(right-left)) < 1e-9
            # One longitudinal restraint lost. Even granting exact force
            # balance by the other wheel, an uncompensated yaw remains.
            lost_l, lost_r = yaw - b*fx, yaw + b*fx
            assert abs(lost_l - 2*b*left) < 1e-9 and abs(lost_r + 2*b*right) < 1e-9
            demand = radius * max(abs(left), abs(right))
            if kind == "push" and force == 22.2 and deg == 0:
                assert abs(yaw + 5.8386) < 1e-9 and left < 0 < right
            # Center of pressure relative to axle. Horizontal force shifts
            # pressure by h*F/W. CG height drops out in static level balance.
            px, py = x + h*fx/weight, y + h*fy/weight
            for inward, drive in product((0, .060), (.5, .7, .9)):
                # Hypothetical caster contact beneath the stem, or 60 mm
                # closer to the axle. The latter is a stress case, not trail data.
                c = c0 - inward
                margins, mus, axle_min = [], [], []
                for dx, dy in [(0, 0), *product((-.040, .040), (-.020, .020))]:
                    # Assumed whole-body CG offsets, not measured limits.
                    u, v = px + dx, py + dy
                    slope = (b - w)/c
                    edge = min(c-abs(u), (b-abs(v)-slope*abs(u))/hypot(1, slope))
                    margins.append(weight * edge)
                    # Front/back caster totals. Split each axle by the same
                    # left fraction so that roll and pitch balance exactly.
                    front = weight * (1-drive+u/c)/2
                    back = weight * (1-drive-u/c)/2
                    axle_min.append(min(front, back))
                    p = .5*(1 + v/(drive*b+(1-drive)*w))
                    nl, nr = weight*drive*p, weight*drive*(1-p)
                    assert abs(front+back+nl+nr-weight) < 1e-8
                    assert abs(c*(front-back)-u*weight) < 1e-8
                    assert abs(b*(nl-nr)+w*(front+back)*(2*p-1)-v*weight) < 1e-8
                    if min(front, back, nl, nr) >= 0:
                        assert edge >= -1e-9 and min(nl, nr) > 0
                        mus.append(grip(left, right, fy, nl, nr))
                # Negative axle total invalidates that split. Negative tip
                # margin means no split can work within this contact polygon.
                rows.append(dict(task=kind, y_m=transverse, h_m=h, force_N=force, angle_deg=deg,
                    fx_N=fx, fy_N=fy, yaw_Nm=yaw, L_long_N=left, R_long_N=right,
                    L_hold_Nm=radius*abs(left), R_hold_Nm=radius*abs(right),
                    min_equal_cap_Nm=demand, factored_1p5_Nm=1.5*demand,
                    over_1Nm=int(demand>1), over_2Nm=int(demand>2), over_3Nm=int(demand>3),
                    survivor_force_only_Nm=radius*abs(fx),
                    lost_L_yaw_Nm=lost_l, lost_R_yaw_Nm=lost_r,
                    both_lost_unheld_X_N=abs(fx), both_lost_yaw_Nm=yaw,
                    tier=tier, mass_kg=mass, cg_from_axle_m=x, cg_y_m=y,
                    no_caster_pitch_demand_Nm=abs(weight*px),
                    caster_halfspan_m=c, drive_fraction=drive,
                    tip_center_Nm=margins[0], tip_worst_Nm=min(margins),
                    weakest_caster_axle_N=min(axle_min), feasible_of_5=len(mus),
                    peak_mu_feasible_only=max(mus) if mus else "",
                    M6_separate_proof_ratio=proof_ratio, disposition="HOLD"))

    assert len(rows) == 576
    assert all(r["both_lost_unheld_X_N"] > 0 and abs(r["lost_L_yaw_Nm"]) > 1e-6
               and abs(r["lost_R_yaw_Nm"]) > 1e-6 for r in rows)
    assert min(r["tip_worst_Nm"] for r in rows) < 0
    assert {0, 5} <= {r["feasible_of_5"] for r in rows}
    with (out / "reactions.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})
    return rows
