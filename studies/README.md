# SPARK-1 research • R39

**S30 stays parked. S36 is a fixed-pack design comparison. L13 is rejected for installation.** These digital studies select no vehicle, battery, charger, drivetrain or moving head. No fabrication, lifting, service, charging, powered tests, movement, surveying or purchasing is released.

Socially Perceptive All-Purpose Robot Kit is intended for authorized multi-floor surveys. The long-term benchmark includes normal elevator calls, unlocked doors, autonomous navigation and capture, room attribution, coverage checks and reporting missed or inaccessible areas. The operator sets scope, can stop the survey and approves export. No access bypass, blocked egress or emergency controls. No application software or demonstrated autonomy is included.

## Where to start

| Question | Evidence | Independent disposition |
|---|---|---|
| Can the fixed battery be installed and serviced? | [S36 assembly](s36/assembly.md) and [EE36](../hardware/electrical/ee36/README.md) | [R39](../validation/r39/R39.md) finds all four underside tool paths intersect the required support hooks. Do not remove the hooks for access. Both electrical connector sites conflict with the lead routing. |
| How far can one pack go? | [S36](s36/README.md) and [reconciled mission](s36/results/dispatch.csv) | The 401-minute delayed itinerary leaves 71 Wh. Slower restarts exceed the same dispatch allowance by 77 Wh. The two-pack fallback needs an attended stop and a different mount. These are conditional estimates. |
| Can the revised drive and removable carriers be used? | [G37](g37/README.md) and [load checks](../validation/r39/motion.txt) | The 48 V drive is a fixture hypothesis. Single-line braking leaves unopposed yaw. The 24 V A30 station and 48 V N20 carrier are separate alternatives. Neither belongs in fixed-pack S36. |
| What did the earlier design rule out? | [G36](g36/README.md), [S35](s35/README.md), [EE35](../hardware/electrical/drive35/README.md) | [R36](../validation/r39/R36.md) corrects G36 captured travel to +4/−5 mm and the length to 630 mm. [R37](../validation/r39/R37.md) explains why the older carrier and energy comparisons cannot be combined. |
| Does the head move and see safely? | [L11](../hardware/head/h48/l11/README.md) and [L12](../hardware/head/h48/l12/README.md) | [R38](../validation/r39/R38.md) retains the locked posture. Independent checks found gaps between optical samples, floor-sensor loss and tool conflicts. |
| Could a commercial turntable simplify the head? | [L13](../hardware/head/h48/l13/README.md) | [Rejected](../validation/r39/L13.md). Greater upper mass, trigger contact, support loss and obstructed service outweigh a conditional process saving. |

Each row describes a comparison. The root [BOM](../BOM.csv), [procurement groups](../procurement/orders.csv), parked geometry and print candidates stay unchanged. Do not combine their costs with study subtotals, replacement hardware or common stock. No model predicts installed safety or supplier approval.

## Reproduce the decisive checks

From this research checkout with Python 3.11+ and CadQuery 2.7.0, run the following read-only commands.

```sh
sha256sum -c SHA256SUMS
python3 -B validation/r39/check.py
```

[The independent script](../validation/r39/check.py) checks critical interference, energy and load witnesses on the files here. Reproducing failures is expected. See [source digests](../validation/r39/sources.csv) for the reviewed input archives. The release checklists are acceptance requirements for future review.

For full generator replay use a separate copy of [R35](https://github.com/tysonalcorn/SPARK-1/tree/7637ac60ade4de3295843c39e505424480a096f1) for the published L8–L10, S33, G35 and EE34 dependencies. Place the earlier head directories beside L11–L13 in a scratch copy. Follow each study’s replay notes. The L11 archive included four unchanged L10 files, which remain in R35. Links to older head documents point to that exact public revision. The corresponding document hashes are refreshed. Study geometry, programs, calculations, images and PDFs retain their source bytes.

The [EE35 arithmetic replay](../hardware/electrical/drive35/verify.md) uses its frozen tables. Full historical input generation requires original ZIP containers with exact hashes. GitHub download ZIPs are not equivalent. Preserve the earlier comparisons separately from the current [EE36 replay](../hardware/electrical/ee36/verify.md).

Original project work follows the [MIT license](../LICENSE). Supplier dimensions, restrictions and price references are factual comparisons. Commercial shapes are project-drawn inspection gauges. Linked external sources retain their own rights.
