# Moving interface • unselected alternative

The parked collar and stays are rigid. No powered mechanism was inserted in either assembly. The separate six-body [space study](yaw-reserves.step) examines a direct-drive, annular rotor around a crossed roller bearing. The bearing transmits radial, axial and overturning forces to a fixed pedestal. The motor supplies a couple, with no belt or pinion side load on a motor shaft. This removes the former 303.21 N overhung load problem by changing the architecture. Neither the older 300 N motor nor a torque-limited pinion is carried forward.

## Mechanical check

[IKO CRBF3515ATUU, catalog pp 7–8 and 17–18](https://www.ikont.co.jp/global_data/download/pdf_catalog/cat57151.pdf#page=10) has a 35 × 95 × 15 mm outline, reference mass 0.66 kg, C 17.3 kN, C0 20.9 kN. A 35 mm passage leaves just 1.5 mm radial space outside the 32 mm service reserve. The ring in the STEP is unsplit with the eight inner through M4 sites on Ø45, the eight outer Ø4.5 holes and Ø8 × 4.4 counterbores on Ø83. Mount interfaces Ø56 and Ø74. Provide lubrication access, plug orientation, pilot fits, ground flatness, thread compliance and proof of race seating before use.

Use catalog equations 4–7, Dpw approximately 65 mm, E = Fr + 2M / Dpw in N and mm. Fa / E stays below 1.5. Pr = E + 0.45Fa, P0r = E + 0.44Fa, fs = 20,900 / (fw P0r). [Twelve combinations](bearing.csv) preserve both Z926 interface and actual Z892.5 bearing center. The comparison takes 5.5 kg at Z1086.5 and radius 50, with 4.5g axial plus one or two orthogonal 4.5g lateral components. The interface-only 51.09 N·m becomes 59.22 N·m at the bearing. With both lateral components, the conservative envelope reaches 78.73 N·m and 2.872 kN static equivalent. Using fw = 3 as an additional sensitivity for uncertain shocks gives **fs 2.425**, below the catalog precision target of 3. One axis gives 3.208. Shock amplification may already be partly in 4.5g, so the load cases are explicit. They are not measured duty, life or combined motor ratings. The largest sensitivity needs C0 ≥25.85 kN at the same pitch diameter to deliver 3. A new race requires recalculation. No assembly is selected.

The 61 mm space budget is Z865–926 with Ø206 outside. The pedestal is Z871–885. The bearing spans 885–900. A Ø99/111 rotating bridge reaches the hub at 907–913, outside the outer race with 2 mm radial gap. The Ø160 housing has an Ø176 band. The 25 N annular motor reserve is Z877–902.5, with 3.5 mm axial connector planning space to 906. There is no electromagnetic airgap in this reserve because the rotor and stator are represented together. The central Ø32 solid represents a passage only. It is not a fitted rotary part.

[Tool study](yaw-fit.csv) checks 15 reserve pairs, 16 correctly ordered tool axes, eight blocked late axes and 72 bridge angles at 5° over a full turn against the fixed pedestal, bearing, housing and feed. The undivided motor reserve is excluded from the angular test. Outer recessed screws first, then retained bridge and inner screws. The late outer driver hits the bridge at all eight stations. M4×20 outer and M4×25 inner would give 9.4 and 12 mm gross entry respectively before washer, runout and chamfer allowances. These are dimensional hypotheses only. No fastener is selected. The proxy pedestal, rotor bridge and housing band at 2.70 g/cm³ add approximately 125, 336 and 410 g. Real steel clamping, bracket to tower, brake, cable, encoder, through-bore termination, fasteners and heat path remain extra. The reserve has no assembled motor retention or table connection.

## Drives screened

[QTR160 data](https://www.tecnotion.com/wp-content/uploads/2025/11/QTR160_Specsheet_EN_2.4.pdf) and [mounting guide](https://www.tecnotion.com/wp-content/uploads/2022/05/tecnotion-torque-manual-2.2.pdf#page=14) give two winding options at the same Ø111 opening. Both are quote-only here. Verify the [current revision](https://www.tecnotion.com/downloads/torque-manual/) before treating the motor stack as machinable.

| Per unit | QTR-A-160-17 N | QTR-A-160-25 N |
|---|---:|---:|
| Motor height limit | 17.5 mm | 25.5 mm |
| Mass excluding leads | 665 g | 1,144 g |
| Continuous torque at reference temperature | 4.1 N·m | 9.4 N·m |
| Peak motor torque | 6.2 N·m | 12.4 N·m |
| Sizing current for 1.65 N·m | 1.719 A RMS | 0.859 A RMS |
| Cold 3 I²R | 21.98 W | 7.67 W |
| 75% reduction sensitivity | 1.025 N·m | 2.350 N·m |

Continuous ratings assume the prescribed heat sink and coil temperatures, including a 20°C mount. The torque point and derating fractions are assumptions. The lighter 17 N misses the derated point. The 25 N merits thermal study only. Neither catalog peak establishes survival of the separate 12.14–17.16 N·m adverse yaw challenge. Require independent retention and passive loss-of-power restraint. No torque credit from control software. Qualify torque at actual supply voltage, bus sag, low speed ripple, hot winding resistance, bearing drag and braking energy. A provisional 5 rpm scan would consume 0.864 W mechanical at 1.65 N·m, excluding losses. This is a design point and gives no permitted speed.

The guide calls for a Ø160 H9 housing and Ø111 h7 carrier. Confirm the registration and axial dimensions, clamp steel only across the permitted range and keep force off magnets. Verify heat flow, air gap at every angle and temperature, preload, runout and independent restraint against rotor separation. Require controlled assembly tooling for permanent-magnet forces. The catalog torque is not an arrest or mounting load.

## Communication and privacy remain parked

Retain the articulated iris and local camera concept, physical disk shutter and visible power, independent mast and bounded flex, stationary audio with hardware mute, body-referenced orientation and echo reference. The fit model includes no new audio body, survey sensor, wiring or energized LED claim. Keep the continuous yaw goal separate from finite eye and pitch loops. EH1256-01-0410 remains a candidate for dedicated Gigabit and isolated DC circuits only. No ordinary contacts carry camera USB. No installed bore compatibility, rotary DC derating, pinout, quote, loss-of-limit protection or local power proof is transferred from an earlier study. The earlier 5.710 A lost-limit case at 18 V remains a hold. Verify independent branch cutoff, current and temperature including stall, watchdog isolation on link loss, and de-energized retention before any electrical integration.

Future protected tests require consent for capture, fail-closed privacy, independent mute and indication, neutral and extreme gaze grid, dark flat field with LED off and bright, flare and PWM checks, actual cable curvature and tension, measured pose and timestamp alignment, azimuth calibration, and multi-turn packet and thermal checks in both directions. Maintain independent near-floor sensing and body navigation. A clear eye in this pose provides no map, direction, range or collision evidence.
