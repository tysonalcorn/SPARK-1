# SPARK-1 · R46 and R47 research

**Research only. S30 remains parked.** No design shown here is approved for purchase, printing, assembly, loading, charging, motion or building access. The root BOM and procurement register remain unchanged. The studies include alternatives, placeholders and failed tests. Do not combine their costs or treat a static fit as an operating limit.

**Start with the [R47 decision](r47/SPARK-1-R47-HANDOFF.md) and [visual corrections](r47/EXTERIOR.md).** The 48-inch height is to the mast tip. The parked drawing still has the earlier carrier and battery. The 48 V base and mission battery studies have no combined installed geometry. Three floors and 24 authorized rooms are a modeled benchmark. Autonomous traversal, door use, elevator interaction, survey coverage and consent-controlled data export remain unqualified.

## Decisions in context

| Question | Earlier comparison | What changed |
|---|---|---|
| Can the base carry it? | [R46 alternatives](r46/trade/SPARK-1-R46-trade.md) and [G42](g42/README.md) | [G43](g43/README.md) and the [R47 evidence](r47/EVIDENCE.md) confirm the 48 V H5M11-R148V manual's Z103 mm chassis center and Z300 mm combined recommendation. This supersedes the Apollo-only assumption, including the earlier paragraph of the [supplement](s43-l21/README.md). Permissible attachment moment and abrupt power-loss holding remain unknown. |
| Is endurance enough? | [EE42](../hardware/electrical/ee42/README.md) | [EE43](../hardware/electrical/ee43/README.md) and [independent arithmetic](r47/power/notes.md) keep traction and payload supplies separate. The conditional +93.81 Wh for the 2,880 Wh payload source becomes −46.97 Wh under the hot active-yaw assumption. A lower yaw duty still requires braking, useful coverage and thermal evidence. |
| Which neck is installed? | [L20](../hardware/head/h48/l20/README.md) with the [S43 stepped mount](s43/README.md) has 1,977 whole-vehicle records | [L21](../hardware/head/h48/l21/README.md) and [direct-seat addendum](s43-l21/README.md) have 1,962. These replace one another. The nominal 7.233 kg direct upper still needs independent restraint, guard, rotary and fastener qualification. |
| Can the arm open a door? | [G43 arm](g43/arms.md) and [independent arm results](r47/arm.log) | Adding 250 g for the unweighed hand exceeds the elbow's 9.6 N·m rated-at-speed reference in all 37 modeled pull poses. Neither this reference nor a button or static extension case establishes safe holding. |
| Can the samples be built? | [S42 samples](s42/README.md) and [R46 containment review](r46/tabletop/decision.md) | [R47 bench evidence](r47/tabletop/gauge.md) still finds end escape, early tool sequencing and closed-cover conflicts. No load, even for an inert tabletop exercise. |

## Read the drawings with these corrections

The silhouette claim on page 1 of the [S43 review](s43/S43-review.pdf) describes intent. The [S43 paired CAD](s43/results/paired.png) shows unresolved differences from the approved exterior. Black cylinders represent caster travel. The equal gray fascia and accent are a palette issue. The neck, cable loop, simplified forearm and tray need actual design work. A comparison image cannot certify a machine or a finish.

The optional [split cover geometry](r47/r47-cowl-study.step) and [editable study](r47/exterior.py) apply shallow relief to a **provisional** early interface only. These two uncolored parts do not install a battery, qualify a print or select a later design. The study adds 5.53 g at assumed solid density and checks the added relief only. No other later revision is included. See [R47 visual evidence and limits](r47/EXTERIOR.md).

## Reproduce and trace

Use [offline restoration](r47/PUBLIC.md), [archive identities](r47/sources/archives.csv) and the [exact member map](r47/sources/members.csv). The review documents preserve their original dates and status. References to a pending review or an earlier handoff describe that stage. Published files confer no hardware approval.

All earlier sources are pinned to public SPARK-1 revisions. [R39](https://github.com/tysonalcorn/SPARK-1/tree/242759aabd9d43e75986785785afe4fbe366af1d) supplies one ledger. [R44](https://github.com/tysonalcorn/SPARK-1/tree/7093402d2629b4ead178030757c29a369f8724f4) supplies the S39–40 fixture. [R45](https://github.com/tysonalcorn/SPARK-1/tree/eb71c6e28cead6dc743a9f61861e82b07802c733) supplies S41 and reused head data. The [R46 handoff](r46/HANDOFF.md) and [R47 handoff](r47/SPARK-1-R47-HANDOFF.md) distinguish reproduced calculations from unmeasured behavior.

Nine relative links in the original study folders resolve after offline restoration. For direct browsing use these mapped targets.

* S42 draws on [sections](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39-kit/results/sections.csv), [plates](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39-kit/results/plates.csv), [meshes](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39-kit/results/sections.zip), [print checks](https://github.com/tysonalcorn/SPARK-1/blob/7093402d2629b4ead178030757c29a369f8724f4/studies/s39-kit/printing.md) and the [S41 study](https://github.com/tysonalcorn/SPARK-1/blob/eb71c6e28cead6dc743a9f61861e82b07802c733/studies/s41/README.md).
* L21 uses [G43 locations](g43/results/locations.csv), [upper assembly](s43/results/upper.csv), [occurrence ledger](g43/results/installed.csv) and [R46 trade ledger](r46/trade/ledger.csv).

Original research content follows the project [MIT license](../LICENSE). Product names and source links identify comparisons only. No upstream license is replaced.
