# R55 · EE52 power and endurance review

**Keep the electrical design on hold.** This is a digital replay of the EE52 two-drive study with the L28 pickup model. L29 changes the yaw hardware. Apply its measured duty, release and arrest loads before using these estimates for that head.

From this report directory run `python3 energy.py` and compare with `energy.txt`. Only six EE52 tables are needed under `../EE52/hardware/electrical/ee52/tables/` — `mass.csv`, `stages.csv`, `energy.csv`, `gate.csv`, `windows.csv` and `wheels.csv`. The replay integrates 38 stress cases including cold and interrupted legs. A true integration flag means the curve lasted for the modeled period. The separate reserve and burst checks still apply.

## Endurance

Against 15.60 Ah per rail, the three-hour service estimate uses 12.75 Ah upper and 11.97 Ah propulsion. Four hours uses 17.35 and 16.34. Optimistic efficiencies reduce these to 14.85 and 14.46, but adding rear restraint release brings propulsion to 16.97 Ah. No credit for deleting a restraint without a qualified substitute.

The uninterrupted survey reaches reserve at 142.69 minutes. The model cuts off at 223.20 of 469.38 planned minutes. Three field legs and a separate desk handoff require attended isolation and swaps. Three pack pairs take 624–669 minutes, two take 732–925. Leg three leaves only 13.52 extra idle minutes or 5.44 active hold minutes before reserve.

## Independent limits

At the imposed cold end-of-leg depth, the 726 W upper burst gives 39.916 V. Meeting the project 40 V screen at fixed depth requires removing at least 42.64 W or limiting external resistance to 11.77 mΩ versus 16.25 assumed, before tolerances.

At a 6.35 mm lip with a 31.75 mm gap, 0 of 1,152 rear cases meet assumed friction 0.60 at factor 1.5. Even without factoring only 192 do. In the adverse front case, 472.47 W exceeds 460.8 W. Slowing to 48.64 mm/s still demands 22.57 Arms versus 20.4. With ideal equal rear sharing, copper loss alone at fixed torque exceeds available power after inverter losses.

[Motor family](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=9) and [converter](https://www.meanwell.com/Upload/PDF/rsd-500/rsd-500-spec.pdf) references identify components only. Loaded efficiency, winding resistance, derating, fault interruption, grip and physical stopping remain unverified. No procurement, fabrication or powered release.
