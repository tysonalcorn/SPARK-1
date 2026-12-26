# SPARK-1 · R45 research

**Digital studies only. Hold fabrication, assembly, loading, movement and power.** This branch preserves evidence for the Socially Perceptive All-Purpose Robot Kit. S30 remains parked. No complete inert fixture, head support, drive or electrical system has qualified for use. The canonical [BOM](../BOM.csv) and procurement records are unchanged. Study prices describe alternatives and overlapping subsets. Do not add them to the vehicle estimate.

Start with the [independent decisions](r45/HANDOFF.md), then use the [public replay instructions](r45/PUBLIC.md). The first question for a future separately authorized test is whether a restrained loose corner and captive seat can fit the actual hardware. Even the horizontal ladder requires independent support and loose-part containment.

| Study | What the evidence shows | What prevents release |
|---|---|---|
| [S41 torso](s41/README.md) · [illustrated review](s41/S41-review.pdf) | 28 angle stations, horizontal and upright fixture alternatives, bracket and panel checks | The [full rail lip](r45/joint/results.md) raises predicted screw conflicts to 36 of 144. Coupled displacement can bind the bed. An unsecured rib has an 80 mm fall path. |
| [G41 support and mobility](g41/README.md) | 340 nominal staging checks and 200 footing checks clear | A surviving M6 reaches 21.22 kN against 19.50 kN proof. No passive brake setting satisfies the compared heavy and light cases. |
| [L19 head](../hardware/head/h48/l19/README.md) | The crown obstructs all 16 lower driver gauges if fitted first. The cradle and wall fixture are alternatives. | The wall fixture clashes with G41. Neither design demonstrates independent fall arrest. |
| [EE41 energy and inert interface](../hardware/electrical/ee41/README.md) | A 2.88 kWh study has 323.46 Wh remaining after reserve in one modeled survey and a 743.75 Wh deficit at high duty. | All 144 inherited drive minima fall below 40 V. Pack fit and connector retention fail. Keep the stand electrically empty. |

The multi-floor survey remains a hardware design goal. No autonomous navigation, door operation, elevator use or capture was demonstrated. Drawings show alternative arrangements. A clear tool gauge or offline slice alone establishes no physical compatibility.

## Earlier evidence

The [R44 snapshot](https://github.com/tysonalcorn/SPARK-1/tree/7093402d2629b4ead178030757c29a369f8724f4) supplies the unchanged S39 and S40 files. The four relative references in the frozen S41 text open in a restored working copy. Direct links here go to the same pinned [review PDF](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39-kit/S40-review.pdf), [cuts](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39/results/cuts.csv), [stock](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39/results/stock.csv) and [plate results](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39-kit/results/plates.csv). Refer to [S41's corrected profile citations](s41/results/profile-urls.csv). The 21 offline jobs match R44. This review did not rerun the slicer.

The [R39 snapshot](https://github.com/tysonalcorn/SPARK-1/tree/242759aabd9d43e75986785785afe4fbe366af1d) supplies one earlier head role ledger and the provenance of the electrical mission comparison. See the [archive identities](r45/sources/archives.csv) and [member map](r45/sources/members.csv) for the exact sources. The root MIT license covers original SPARK-1 work. Manufacturer documents, slicer presets, software dependencies and product names remain with their respective owners.
