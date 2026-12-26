# S44 • Integration accounting

SPARK-1 • Socially Perceptive All-Purpose Robot Kit  
Original MIT research. No physical measurements, supplier acceptance, hardware or motion release.

**Use load44.csv for the current comparison.** Run from the directory containing the active S44 model. Replace MW and L21 with the masswork directory and the frozen L21 archive.

    python3 -B MW/load44.py L21
    python3 -B MW/checkload44.py L21

The first command needs CadQuery 2.7.0. The second uses standard Python to check input hashes, counts and moment balance. Rebuild if model.py changes. The output hashes in load-inputs44.csv refer to the exact source, table and archive inputs for that run. For the underlying S30 join and density choices see MASS.md.

## Read the comparisons

- installed44.csv contains each retained R and new N ID once plus a non-CAD 63 g motor lead at Z950. Retired44 entries must stay out. L21 combines its 715 component masses, six common neck screws and that lead. All three cases hold these and the B60 nominal mass constant. Remaining low and high cases are planning sensitivities, never guaranteed bounds. New cover and fastener solids use model metadata. The growth finish line covers extra paint only.
- module44.csv first reports groups. Growth, aggregate, upper_only and arm_extended are comparisons, never cumulative inventory. S44_with_02 keeps the old lower carrier study, including its disputed caster allowance. S44_without_02 removes only 02-carriers. Eight retained battery mount fasteners stay. Hermes_arithmetic adds 60 kg centered in plan at Z103 to this upper mass. No legacy 10 kg lump, second head, second battery, duplicate support or mobile approval.
- A 500 g challenge sits at (−12.6, −265, 930) mm or at X722.4 when straight. Signed receiver moments are gravity only about the body center in plan. Growth uses explicit count or stock equivalents in growth44.csv. The receiver is an equivalent amount of metal only. Arrest allowances are mass sensitivities at the shoulder, not sized brakes. No cable dynamics, re-anchoring loads, door/contact loads, latch cycles, inertia, braking or tip claim. An equivalent under 50 kg and Z300 still requires a proven interface, real CG, drive, braking and end-to-end validation.
- link44.csv uses the G43 planar split and local XZ coordinates at full reach, with S44 masses, grip and forearm finish. The three inline axes are spaced 315 and 305 mm. Only downstream links contribute. The three ratings are G43 catalog comparison values, not stall or power-loss arrest ratings. This does not simulate a clear transfer or authorize simultaneous load and motion.
- pack44.csv keeps the cassette, upper hardware and X/Y allocation fixed. The first case substitutes mass at the original center, even if the pack intersects the base. The second places the case bottom at 375 mm, just 10 mm above the manual deck height. Other solids do not move. These are optimistic first moments, never an assembly. Negative width or floor margins reject the bare envelope. Positive dimensions do not prove clearances, orientation, lead access or retention. The B60 floor sits 117.5 mm below this 365 mm deck at the modeled low position. Clipping through an OEM chassis cannot earn CG margin.
- energy44.csv compares EE44 electrical scenarios unchanged at 65% or 75% usable depth with a further 20% dispatch reserve on that usable portion. OEM traction is separate. A positive margin does not qualify peak voltage or full arm duty. Changed mass, thermal conditions, efficiency, route or longer elevator waits require new evidence. No cold exchange, charge or uninterrupted survey authorization.

## Provenance

The [48 V Hermes](https://www.slamtec.com/en/48v-hermes/spec) is a conditional comparison. S43 direct-seat supplement documents H5M11-R148V rev 1.8 pp. 7, 21, 24–25. Use 365 mm excluding controller, 50 kg payload, Z103 nominal and Z300 guidance. Shutdown allows free pushing. Neither holding torque nor admissible loaded moments are established.

G43 joint_parts.csv from SHA-256 ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd is saved as g43-link-map.csv. The EE44 working whole.csv extract is saved as ee44-duty.csv. Its exact digest is pinned in the load script. EE44 common.py SHA-256 50c78c2e043ea6a2d63cb5b1fa1edc4d4d0b8ee34bb9b7f91b73c9460bca5606 supplies the five nominal case tuples. Confirm these against the frozen electrical return before making a sourcing decision.

The [manufacturer manual](https://cdn.shopify.com/s/files/1/0673/6848/5000/files/SLAMTEC-48V_Hermes-User_Manual.pdf?v=1788010119) and [manufacturer CN specification](https://www.slamtec.com/cn/48v-hermes/spec) need exact delivered-variant confirmation. In particular the 60 kg comparison excludes a separate OEM controller where supplied separately. The growth lines do not cover that controller. If it weighs m kg at Z500, subtract m kg from available_kg and add 0.2m kg·m to about300_kgm. A 1 kg controller already overturns the no-growth full-reach CG comparison when the nominal clearance moment is less than 0.2 kg·m. Verify mass, mounting plane, center, access and added wiring. A lighter controller cannot cure the existing envelope interference.
