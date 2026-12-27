# Wheel module cost, mass and power

**G67 is rejected.** The wheel-side rotor preserves a brake path if the reducer disengages and the downstream assembly stays intact. Seizure, a broken key, a failed common rail, lost retention and uncontrolled spring application are separate failure modes. See the [fault replay](brake69.md) and [service evidence](fit69.md).

## What the money covers

| G67 comparison (USD) | First corner | Four as one batch |
|---|---:|---:|
| Component indices and raw stock | 927.81 | 2,880.40 |
| Shop operations at an assumed 90 per hour | 549–1,395 | 1,755–4,410 |
| Fasteners, keys, other stock and consumables | 50–132 | 130–395 |
| **Partial subtotal** | **1,526.81–2,454.81** | **4,765.40–7,685.40** |

The batch shares bars, plates and setups. The nominal two-plate layout has 1 mm minimum edge waste and 3 mm between rectangles. Check the actual saw kerf, workholding, plate thickness and finish allowances before crediting that yield. A householder would still need a precision supplier for the spindle, seats, keys and inspected endplay. The four brakes themselves, positive retention after a common failure, protection, freight, inspection fixtures and commissioning are open.

The [227-line comparison](../G67/studies/g67/results/coordinated.csv) already includes the four-corner subtotal, the USD 70 elbow and 60 shoulder corrections and the L44 head scope. The remaining USD 12,599.92–18,289.92 brings this variant to **USD 17,365.32–25,975.32 partial**, with 80 unresolved rows. Neither a second motor-controller cost nor the earlier integrated wheel price belongs on top. Stock is conditional, and no subtotal is a procurement list.

Remove 142 entries (19.3911 kg) and add 246 (22.2934 kg), including both replacement rails. The [signed ledger](../G67/studies/g67/results/signed.csv) counts 0.57 kg once per brake including its hub. Net growth is 2.9023 kg. The high-head comparison reaches 132.648 kg or 133.048 kg without relay credit. Substituting another head requires removing the included head first.

## Why the endurance estimate changes

Across 198 stage rows the reference mixed run spends 111 of 180 minutes rolling. Including four grouped pickups it uses 637.03 Wh for propulsion. The 666.84 Wh mild allowance tolerates only 4.679% growth. At 5%, upper and drive margins are +4.92 and −2.04 Wh. The packs have separate obligations. A spare watt-hour on one side cannot erase a deficit on the other.

The reference is an inherited motor proxy. A separate loss model gives +156.78 Wh or −11.65 Wh on the same drive duty, depending on assumed controller idle, losses and drag. The reference four-hour shortfalls are 211.82 Wh upper and 224.99 Wh drive. The 469.38-minute survey shortfalls are 1,378.17 and 1,144.03 Wh respectively. These figures do not establish runtime, cold-start availability, charging or unattended survey completion.

## Source checks and limits

* [Technica P4835](https://www.technicawheels.co.uk/p4835-150-35-45-125-20-vulkollan-drive-wheel-with-plain-bore-keyway-6.html) displayed USD 103.98 excluding VAT. [CubeMars](https://www.cubemars.com/product/ak60-39-v3-0-kv80-robotic-actuator.html) lists 24 N·m at 70 rpm and 750 g, and its [store](https://store.cubemars.com/products/ak60-39-v3-0) showed USD 448.90 with a sold-out indication. The study speeds of 0.06 and 0.15 m/s on a nominal 150 mm wheel correspond to only 7.64 and 19.10 rpm. Neither sustained torque nor electrical loss at those points follows from that catalog rating.
* [Mayr B.8982.EN, pp. 15–16](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-lean/b.8982.en_23-11-2023.pdf) lists the size 80 comparison values of 5.5 N·m, 60.6 W pickup, 6.7 W reduced power and 0.57 kg. Exact matched bore, installed torque range, drop time, emergency work, cyclic duty, monitoring and supplier availability remain open. No supplier document is redistributed.
* Remaining prices and capacity assumptions are carried from the frozen tables. Replays check arithmetic and scope. They provide no availability, fit, durability or safety assurance.

