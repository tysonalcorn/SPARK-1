<!-- SPDX-License-Identifier: MIT -->
# Source and cost reconciliation

**Keep S30 as the parked project reference.** S64 uses S63-P/L42 to investigate door geometry. B44, C44 and the L46 variants below are separate comparisons. No total represents an orderable or tested vehicle.

| Case | Partial USD | Additional currency | Outstanding scope |
|---|---:|---:|---|
| S64 host, S63-P/L42 parked | 12,984.56–15,614.56 | CNY 9,116 + EUR 3.70 | 55 rows |
| EE69 B44, G66B and L44 | 13,685.25–20,475.25 | CNY 9,116 | 85 rows |
| EE69 C44, revised G67 comparison and L44 | 17,462.05–26,072.05 | none indexed separately | 80 rows |
| B44 with the L46 moving head substituted | 13,758.29–20,230.29 | CNY 9,116 | Different scope, 45 head rows unresolved or non-USD |
| C44 with the L46 moving head substituted | 17,535.09–25,827.09 | none indexed separately | Same substitution |

The [matched ledger](cross69.txt) includes the USD 130 arm adjustment once. B44 has a USD 7,686.31 purchase comparison plus CNY 9,116 before fabrication. C44 adds USD 96.73 to [G67](account69.md) for a distinct D1 regulator. Keep S270 for the arm. Do not add four wheel modules or another head again. Prices are study references or allowances. Freight, compliance, tooling, unavailable items and unpriced lots can change the result.

The L46 moving comparison replaces USD 4,836.22–9,176.22 of L44 with USD 4,909.26–8,931.26 at the same assumed USD 90 per paid hour, before freight and tax. Its USD 1,076.26 component references are only one part. The author’s distinct owner/shop scenarios give USD 3,974.26 and 9,311.11 including selected extras. Neither prices a qualified rotary stage. With high allowances the head substitution adds 1.511 kg, yielding 131.489 kg on S63-P or 134.159 kg on the original G67 ledger before electrical redesign. EE69’s 134.148 kg C44 regulated case already adds 1.5 kg to G67 independently. Do not use their near-equality as evidence of integration.

G68’s Kinco comparison removes USD 1,085.33–2,185.33 of G66 station scope, then restores the same CNY 9,116 module price. Its apparent savings are missing supports and installation, with no new brake qualification. Four SWD125 modules alone would index USD 14,052.36. The [alternative ledger](../G68/studies/g68/results/accounts.csv) keeps unpriced modules open. The [seven module and five brake references](../G68/studies/g68/results/comparisons.csv) include development and non-stock items. A motor-side brake does not arrest a mechanically disconnected wheel.

## Power supply and service

Page 5 of the [CubeMars driver instructions](https://www.cubemars.com/data/cms/202610/ak54-4810-2d-a2-driver-installation-instructions.pdf) specifies 18–52 V for the compared AK-DRVs-12S_V3.30 electronics. Reviewed document SHA-256 `9091effdba93e506bb575710a3ea610a437ad73d90c737a28281ebfa8cdab560`. Confirm the exact revision shipped. A 54.6 V charged pack is **2.6 V above** the ceiling before any regeneration. Reject a direct connection. A regulated alternative still needs reverse energy control, cold and transient margins, protection and thermal evidence. No manual is included.

Three-hour mild propulsion / upper demand in Wh is 742.35 / 630.40 for B44, 540.49 / 630.40 for the conditional C44 regulated budget, or 759.29 / 656.80 with adverse losses. Each supply has its own 666.84 Wh mild allowance. The 485.77 Wh drive row before regulation and G67’s inherited 637.03 Wh proxy represent different hypotheses. A 5% increase in upper demand leaves +4.92 Wh at the standard 630.40 Wh load. Adding a sustained 7.247 W before applying that increase yields −17.91 Wh. Reducing capacity 5% instead yields +3.10 and −18.64 Wh respectively. See the [mission and reserve checks](packs69.md).

For home assembly, keep printed panels nonstructural. Require source-backed bearing fits, spindle surfaces, keys, rotor runout and endplay from a qualified precision process. Bench access, torque references, independently supported exchange and connector release must be demonstrated before treating the tools or labor as sufficient. The 10.65 USD fixture material allowance in G68 is outside vehicle pricing.
