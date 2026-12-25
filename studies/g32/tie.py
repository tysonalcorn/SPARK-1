"""Stationary shoulder tie transfer and clearances. Envelope dimensions only."""
import math
import cadquery as cq
from common import single

Z_PAIR = (777, 817)
X_PAIR = (-35.6, 10.4)
TIE = "G23_tie"
AXIS = (0, 1, 0)


def axial(x, y, z, radius, depth):
    return cq.Solid.makeCylinder(radius, depth, (x, y, z), AXIS)


def socket_screw(x, z):
    # M5 x 16 shape, tool side +Y, 4 mm AF and 2.5 mm deep socket.
    # No helical threads or tip relief in this interference gauge.
    q = axial(x, -150, z, 2.5, 16).fuse(axial(x, -134, z, 4.25, 5))
    socket = (cq.Workplane("XZ", origin=(x, -128.5, z))
              .polygon(6, 8/math.sqrt(3)).extrude(3).val())
    return single(q.cut(socket))


def build(parts):
    sub = {}
    tie = parts[TIE]
    for i, x in zip((-1, 1), X_PAIR, strict=True):
        k = f"G28_R_web{i}"
        # The extra 6 mm of web stock faces the center gap on both sides.
        boss = cq.Solid.makeBox(12, 20, 60, (x-6, -161, 767))
        q = parts[k].fuse(boss).clean()
        for z in Z_PAIR:
            tie = tie.cut(axial(x, -142, z, 2.75, 8))
            q = q.cut(axial(x, -154, z, 2.5, 14))
            sub[f"A32_ring_{i}_{z}"] = single(axial(x, -135, z, 5, 1).cut(
                axial(x, -136, z, 2.65, 3)))
            sub[f"A32_M5_{i}_{z}"] = socket_screw(x, z)
        sub[k] = single(q)
    sub[TIE] = single(tie)
    return sub


def sensitivity():
    # This is a local bolt-group challenge, not the load a whole arm can carry.
    # Bound a 5-degree free drop and another degree during an ideal constant
    # average deceleration. Use the peak gravitational moment throughout.
    rows = []
    for gravity in (6.0, 9.95, 10.277):
        for fall in (0, 1, 5):
            comparison = 1.5 * gravity * (fall + 1)
            for share in (0.5, 1.0):
                # A pure overturning couple across two 40 mm-spaced rows.
                # Separately report in-plane torsion and the head pressure proxy.
                pitch = Z_PAIR[1] - Z_PAIR[0]
                radius = math.hypot(X_PAIR[1] - X_PAIR[0], pitch) / 2
                axial = comparison * 1000 / pitch * share
                transverse = comparison * 1000 / (4*radius)
                rows.append(dict(gravity_Nm=gravity, free_deg=fall,
                                 stop_deg=1, factored_average_Nm=round(comparison, 5),
                                 row_share=share, tension_N=round(axial, 4),
                                 separate_equal_torsion_shear_N=round(transverse, 4),
                                 gross_head_annulus_MPa=round(axial / (math.pi*(4.25**2-2.65**2)), 4)))
    return rows
