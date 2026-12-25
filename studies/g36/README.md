# SPARK-1 • A supported low battery exchange

**Keep the fixed tray and route the cartridge forward. Keep the gates closed.** This is a stationary, unpowered engineering study. A central blade and a pair of overlapping side channels give the cartridge two ways to stay supported. Those parts terminate at separate bench interfaces. Their foundations, the controlled draw mechanism, fault restraint and electrical isolation still need engineering and evidence. This revision does not authorize fabrication, service, charging, movement or ordering.

![Cross sections from the actual CAD show central support, independent catch channels and the separate mounting planes](station.svg)

[Three STEP and BREP views](results/station.zip) · [Solid index](results/station.csv) · [Editable model](station.py) · [Load checks](loads.py) · [Assembly review](service.md) · [Replay](replay.md)

## What changes

The original 720 Wh cassette weighs **5.905 kg loaded in the model**. The allocated pack weighs 4.500 kg. The other 1.405 kg belongs to the cartridge, including its clamp halves. Four wire and connector gauges carry no mass credit. Adding 0.500 kg at one forward connector location gives a sensitivity of 6.405 kg. A steel fork and pin model adds 0.694 kg in the workshop, bringing the upper comparison to **7.099 kg**. These are estimates. The center of mass advances from X16.74 to X43.11 mm, already past the original front guide, even before the draw starts. Never suspend this load from a lead or draw pin.

- **On board** the two original runners gain tapped heel supports. Both guide arches gain side keys. The liners have a 0.9 mm return bevel. Net modeled change is **+41.8 g** against the G35 small cassette, with the original carry hardware counted once. No visible skin change, powered lifting axis or added travel mass for the service stand.
- **Off board** the primary blade is 80 mm wide. Each aluminum side channel has a separate mounting footprint, a lower ledge starting at X82 and a return lip over the metal lid edge. Should the steel blade drop away, the cartridge has 53 mm of initial longitudinal overlap with those ledges. The channels also bound lateral drift and upward movement. Positive forward abutments and two transverse M8 stop gauges bound the received case. The worktop interfaces are deliberately separate. A single weak stand carrying all three defeats this arrangement.
- **At the vehicle** the full reconstruction includes the registered L8, L9, K10 and L10-F layers and excludes both superseded rear camera screws. [The combined check](headroute/inspection.csv) finds zero nominal clashes for 16 revisions against 2,141 seated records, 18 dock parts against the exposed assembly and both transferred states. This count differs from the 2,066-body partial comparison because earlier registered layers are included. The dock clears tray hardware by 73.30 mm and the new neck and sensors by 154.56 mm. The 405 mm cartridge sweep retains 31.10 and 111.77 mm respectively in the underlying G35 check. Vertical extraction remains blocked.

## What the load calculation establishes

[Four mass cases](results/masses.csv) × 406 positions × ten support configurations give [16,240 support records](results/track.csv). Each bearing contact is inset from its gross edge. The calculation finds the signed distance of the vertical reaction to the convex hull of the available contact locations. The guarded challenge adds ±3 mm center and placement error per axis, a 1° slope on each axis and ±20 N axial plus ±5 N lateral force at 56 mm above the support plane. These are sensitivity inputs only. No drive, grip, cable or lid supplies hidden holding torque.

| Removed path | Guarded points outside / 1,624 | Least projected margin |
|---|---:|---:|
| None | 0 | 59.62 mm |
| Whole primary blade | 0 | 51.62 mm |
| Both independent channels | 0 | 23.97 mm |
| Rear guide | 0 | 3.62 mm |
| Front guide | 0 | 32.62 mm |
| Common loss of all external support | 1,624 | 1,052 points have no contact |

This resolves the earlier loss of the **single bed** in projected geometry only. The envelope counts potential contacts at two levels. They need not engage simultaneously. It omits roll, yaw, friction, impact dynamics, compliance, tether loads and suspension travel. The high snag case applies 25 N sideways at 121 mm height and leaves 1,079 failures if both channels are absent. The [service checks](service.md) explain why the model cannot support an exchange yet.

## Building survey implications

Keep the operational goal of authorized multi-floor surveys separate from these fixture checks. [The motion and energy note](mission.md) includes concrete door, elevator, wheel, clearance and timing limits. The bolted tray stays usable in principle. There is no powered stow mechanism, blanket door-opening capability or live connector test.

## Cost and disposition

The [13-row comparison](increment.csv) and [36-row occurrence map](station-map.csv) are excluded from the parked procurement register. They replace the relevant alternative parts only if selected. One PWR-01 remains installed, with additional packs treated as disconnected spares. The independent work surfaces, anti-runback control, fixture anchorage, full electrical barriers and guarding are open items. [Fastener prices](caps.csv) total **$1.04 for eight on-board screws and $4.16 for fourteen fixture screws** before delivery and taxes. No stock or order is assumed.

[One-off processing assumptions](allowance.csv) use the same $115/h and $140/h sensitivity rates as the public workshop lots. Four sets of secondary operations and a machined channel pair give $1,787.01 labor. Allow $1.60 and $770.69 as rough metal-volume proxies for two heel blanks and two oversize channel billets, using the procurement model's $420.98 per 288 in³ comparison. This proxy does not price the actual 6061 thickness or certify availability. The cage pair would use just 20.8% of the 8,640 cm³ billet volume. CNC access to both returns, corner radii and stock flatness require shop review. The steel blade stock, external bases, finish and proof remain TBD. Retain these figures as an isolated scenario. Combining them with the parked retention lot, rolling rail option or unmodified G35 blank allowances would double count work.

The [commercial rail comparison](slides/README.md) remains a separate option. Two guide assemblies and screws price at $329.10 before their stand. A rail carriage is 24 mm tall against a 21 mm local slot, and still requires pitch restraint. The sectioned static concept uses no rolling carriages. All project geometry is original and supplied for MIT engineering review. Supplier names, ratings and linked publications remain with their owners.
