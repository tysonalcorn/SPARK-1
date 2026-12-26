# SPARK-1 independent review R54

**Keep the S48 exterior. Do not advance this model to fabrication, assembly, lifting, charging or operation.** The silhouette and maintenance study can be retained. No combination yet demonstrates an independently arrested moving head, a controlled stop on a failed wheel, supported module removal or the full site survey.

## What the CAD supports

The 2,208 S49F occurrences include two analysis gauges. The remaining 2,206 retain the S48 width, length and mast height of 629.7 × 630 × 1219.2 mm. The 493 skin IDs, volumes and bounding extents matched the earlier S48 native assembly. This checks geometry and scale. Surface finish, clearance under deformation and print quality still require inspection. Retain the sculpted ivory, navy and orange pods, tray, long folding arm, independent optical cradle and camera. The mast cap is at 1219.2 mm. Crown hardware ends at 1141.35 mm.

The [systems replay](systems.txt) sums 2,208 CAD records and 36 allowances or test loads to 103.8622 kg, with model CG at (9.84, −21.78, 345.64) mm. Of this, 38.4967 kg is booked outside the solids. It includes a 0.5 kg challenge and four 5 kg drive placeholders. The fixed head accounts for 1.550 kg of the 1.760 kg reduction versus S48. After the earlier allowance corrections, changing the controller tray and upper lid saves only 0.260 kg. Retiring yaw does not meet the goal.

| Exclusive comparison with nominal 5 kg drives | Model kg | Interpretation |
| --- | ---: | --- |
| S49F with shared regulation and mechanical overlay | 106.223 | Stationary seat |
| Shared with L28 keyed hardware | 109.999 | Only 0.83 g left to the internal 110 kg screen |
| Shared with raised case | 110.009 | 9.31 g over, before unbooked hardware |
| Split with raised case | 109.456 | Protection, heat and fit unresolved |
| G50 front drives and fixed rear pair | 99.264 | Stationary alternative, turning fails |
| Same G50 with keyed mass | 103.040 | Mass substitution only, before case adjustment |

The 110 kg boundary is a planning comparison, not a structural rating. Weigh one complete drive cartridge with brake, hub and wiring, plus its actual support and fault capture, before refining any small saving. Require a measured mass and CG ledger for every configuration. The 7.908 kg D and 7.947 kg U battery transfers include their bars. The stand mass is separate. No handler qualification follows from these estimates.

## Counterexample at the start of service

With 2.10 kg of the existing safety pool relocated to X226, the 62-piece 3.201 kg controller tray becomes a 5.301 kg handled assembly. Its center is 56.43 mm beyond the front bearing edge at X78. Gravity alone gives 2.93 Nm of forward moment. Under the study 3g vertical and 0.5g horizontal challenge, the installed lines carry +260.64 N and −104.69 N. One remaining runner must react 7.80 Nm. A 78 mm strip model predicts 2.33 mm local tip deflection under the 2.10 kg provision at 3g, larger than nominal receiver clearance. These estimates do not rate the cleats or fixture.

I replayed the [actual G50 alternative](transfer.txt) with both receiver solids. The 25 shield positions, 76 fork positions, four tool and screw cylinders and 64 conservative straight transfer gauges gave zero positive intersections over 402 candidate pairs. These are unstrained prescribed paths with no harness. Only 42 of 160 imposed rigid stack cases remain positive.

A separate test lets the assembly pitch forward about X78 at Z240 until the nose touches a runner. The rear throat closes when 148 sin θ + 4 (cos θ − 1) reaches 0.9 mm. That gives 0.34845° and only 1.24064 mm of nose travel. With the specified 1 mm nominal gap, downward placement latitude at first transfer is just 0.241 mm. Losing 0.10 mm per face reduces travel to 0.965 mm. At zero stroke the linked abutments themselves block the assumed rotation. At 0.1 and 1 mm of withdrawal they clear. Nominal takeover then clears in CAD. With a 0.40 mm lower dock the two rear lips would overlap by 6.20 and 5.13 mm³ **per side** at the intended landing, respectively. In reality they would take load earlier. This predicts possible binding or an unintended reaction path, not an observed drop.

Require positively captured support before either lock is unloaded, controlled anti-pitch and anti-runback, two proven foundations, independent cable custody and a safe recovery path. A future inert proof must instrument takeover with production tolerance, loaded deflection, one support absent and all detachable leads secured. The nominal sweep cannot authorize a home swap.

## Coupled limits

- [Drive](drive.md) compares the 51 Nm catalog point with 37.706 Nm powered challenge. Rear passive climb needs friction up to 0.918 against the 0.60 assumption. Only 14 of 72 pivot cases pass individual tire limits with proportional loading. None is robust to the extreme splits. Longitudinal force alone cannot recover yaw in any of 3,888 unilateral braking cases. Require a rear contact arrangement that can steer or roll laterally, positively retained wheels, independent wheel arrest and measured braking on varied surfaces. The direction stays inside the approved pod envelope.
- [Head](head.md) identifies roof-blocked tie access, cable-window interference at +0.51 mm, a 5.48–5.68 kN reversal sensitivity and a hot delay threshold of 47.02 ms at 1 rpm in the specified case. Stage controlled retention before closure and preserve independently movable eye and camera hardware. Require a rated secondary path, service capture and proof of optical, cable, privacy, thermal and stop behavior.
- [Electrical](energy.md) separates upper and propulsion dispatch. At the 15.6 Ah limit per pack the designated service workload uses 13.37 and 13.97 Ah in three hours. The heavier continuous trace crosses propulsion reserve after 175.73 minutes and reaches 18.21 and 19.16 Ah in four hours. The independent cold burst check fails even on the shorter schedule. A favorable attended turnover estimate of 658–768 minutes includes service stops. Fifty-four of 138 calendar entries contain failed end bursts. The 24-room three-floor survey remains unproven.
- [Combined sensitivity](cross.txt) shows another mismatch. EE51 carries a 95 W moving yaw allowance plus a 12.4 W coil model inherited from an earlier mechanism. L28 proposes a 24 V pickup at 83.4 W for 140 ms and 9.3 W released hold. At 1.65 Nm, simultaneous adverse motor and brake pickup is about 115 W. At the 4.24 Nm disturbance the illustrative released and pickup loads are 217 and 291 W. The 216 W nominal module comparison cannot establish transient, rail voltage or thermal suitability. These are conditional peaks. Do not turn them into continuous consumption, assume simultaneous pickup is necessary, or credit a sequencing reduction without an independently retained load. Require a matched motor, brake, regulator, controlled startup and measured duty profile.

**Decision for the next revision.** Keep the external geometry fixed. Evaluate one instrumentable wheel-and-brake module and its passive or steered companion before committing packaging. In parallel, resolve mechanical load takeover and the yaw power interface. A coherent next model needs those changes on one installed parts ledger with voltage, stop and recovery limits tested together. Door, elevator, self-connection and survey functions remain goals for authorized use. No application, field operation, certification or procurement is included.
