# S43 supplementary check • L21 direct seat

**Keep S43 frozen. Advance the L21 direct seat only to independent review. No physical work or release.** This supplement changes neither canonical inventory nor the full-scale parked comparison. The images use original CAD, viewed from below at common scale.

![Two mutually exclusive upper receivers](mounts.png)

## Match and scope

- S43 review archive SHA-256 94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f
- L21 review archive SHA-256 de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86
- L21 reuses S43's exact **intermediate** coexistence archive and its index. The final S43 paired index and upper mass ledger also match byte for byte. The crossmembers and shoes are absent by design. Never put both receivers in the same assembly or charge for both.
- Readback of the L21 integration BREP matches 1,962 records. Of those, 1,247 existing records match S43 lower IDs, bounds and volume. This includes six common post screws. The remaining 715 use the L21 mass table. The highest geometry remains at 1,219.2 mm. That is the antenna tip, not an additional mast clearance. In ownership.csv, zero neck allocation means a part is accounted for elsewhere. No zero-mass vehicle assumption follows.
- Upper comparison including the six screws is 7.16954 kg before motor leads, compared with 9.92827 kg in the four-bar model. A 0.063 kg lead allowance at Z950 gives 7.23254 kg. Relative to the older 8.50529 kg L20-only quantity the nominal saving is only 1.27275 kg. Complete physical restraint, cable and power hardware remain unresolved. L21's $250.97 tabletop study is separate and does not enter a mobile BOM.

## Does a lower pack suffice?

Keep R46's dry partial arm, provisional adapter and body allocation plus 10 kg at Z450, a carried 0.5 kg object at Z930 and a 60 kg base. The [48 V Hermes](https://www.slamtec.com/en/48v-hermes/spec) Z300 combined-height limit is a project comparison using Apollo guidance. It is not a Hermes rating. The upper estimate uses each S43/L21 component's highest Z and the peer ledger's upper bound for other groups. This is a sensitivity. Any change in receiver, shape or actual component distribution needs recalculation.

| Pack at Z460 | Gross | Maximum bare base Z | At manual Z103, combined Z | Maximum pack Z at that base height | Simple flat-case minimum Z |
|---|---:|---:|---:|---:|---:|
| N40 | 100.292 kg | 88.19 | 308.86 | 379.97 | 429.0 |
| N50 | 102.992 kg | 80.99 | 312.82 | 364.32 | 429.5 |
| N60 | 105.792 kg | 73.53 | 316.72 | 353.47 | 431.0 |

The last column uses the earlier 357 mm catalog height before controller, based on a centered, flat, bare case with no frame or guard. That sensitivity remains in budget.csv. Use the manufacturer's more adverse **365 mm** reference below until a controlled drawing resolves the discrepancy. With this change the respective minimum centers rise to 437, 437.5 and 439 mm. The nominal payload recommendation covers more than total mass.

## Manual evidence superseding the earlier S43 assumption

The manufacturer's [48 V support page](https://www.slamtec.com/en/support/48v-hermes) directs the reader to its English manual. The direct download endpoint returned HTTP 403. The [SLAMTEC manual via distributor](https://cdn.shopify.com/s/files/1/0673/6848/5000/files/SLAMTEC-48V_Hermes-User_Manual.pdf?v=1788010119) was accessible and checked. It identifies H5M11-R148V, 28 June 2024, revision 1.8. Source file SHA-256 effa1645c8e479b7c404724aed82472e70d0d2ac3535152356b586c17e70f6e1. The PDF is not included.

- Page 7 gives 465 × 545 × 365 mm excluding controller, 60 kg, 50 kg rated load. The 80 kg maximum is limited to flat concrete. Page 21 gives Z103 for the chassis and recommends no more than Z300 overall. This **upgrades** the earlier S43 sensitivity to explicit guidance for this particular model and revision. It is not a certified safety boundary or an allowable dynamic top-plate moment.
- Page 24 permits free manual movement after completed normal shutdown. Page 25 describes the powered emergency stop as blocking manual movement and a separate brake release control. No evidence of a qualified power-off hold, independent brake path, fault stopping distance or capture under door loading follows. No safety credit for free roll. A controlled comparison would need independent restraint before a support or power transition.
- Verify the exact variant and revision, controller, supplied mass, actual height, reference mounting plane, permissible static and dynamic interface moments, CG and braking before any selection. No supplier contact.

## EE43 narrow bay check on the L21 body

Input SPARK-1-EE43-review.zip SHA-256 ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce. Earlier external sources remain separate. [BOOANT B60 listing](https://booant.com/products/48v-60ah-lithium-battery-pack-samsung-50g-cells) describes an approximate 300 × 175 × 150 mm, 12.5 kg option at $1,310 before shipping and integration. No approved orientation, connector stack, qualification or holding hardware. Preserve the tray and existing controls in these checks.

The narrower B60 removes 4.1 kg from N60. The resulting 101.692 kg is still at an upper estimate of Z310.94 at pack center Z460. Z103 is 18.54 mm above the modeled permissible bare center for that stack. The pack alone would have to descend to Z371.01 to close the moment balance. Even the 365 mm base plus a bare 75 mm half-case puts its center at Z440. At Z445 with just 5 mm of underside space the required correction at Z940 is still 1.445 kg. A 300 mm upright case increases the modeled height further. [Mass sensitivities](manual-budget.csv) also include extra controller or other hardware challenges on top of the 10 kg assumption. They are alternatives, never additive orders. The estimate uses 4.363 kg for a partial arm assembly. Add final grip, arrest, loaded tray, sensors, mounting and wire allowances only after replacing their share of the 10 kg reserve.

[Exact overlaps](bay-hits.csv) use positive volume above 0.00001 mm³ in common coordinates. Exclude only S30 drive carriers and battery group. The [summary](bay43.csv) shows nine screens.

- The 365 mm tall 465 × 545 reservation encounters 248 records, including 127 skin bodies and one tray record. This is an OEM envelope. No cutting or vendor inference follows.
- At Z460 a low centered 310 × 185 × 160 mm guarded B60 box intersects **66** retained bodies. The +500 and −500 mm continuous straight-line swept prisms encounter 72 and 66. At Z445 those counts rise to 67 seated, 73 forward and 67 rearward. Neither leaves a supported route.
- The tall envelope from the actual EE43 narrow STEP misses the frame yet intersects **46 systems and nine tray bodies**. Its separate plug volume intersects the L21 rotary driver by **3,491.31 mm³**. Do not carry forward a stripped aperture result into the occupied vehicle. The low and tall arrangements are alternatives. No connector or floor clearance is implied in the low case.
- The next layout must move the electronics and tray load paths out of the battery service corridor, provide a new receiver and a lower, properly rated power-off restraint. Vertical rotation of the same pack is insufficient. Protect the outer silhouette and arm and consider an independently supported, offboard eye-and-crown study only after restraint review.

EE43 predicts +385.30 Wh traction reserve and +147.27 Wh in its adverse traction case. No endurance is measured. Its low-loss payload case leaves +93.81 Wh on B60 or N60 until additional yaw work is included. If the yaw cost is incremental over the 5.155 active hours, the cold winding case drops to −9.60 Wh and the hot comparison to −46.97 Wh. The 1.30-hour scan-only mode would leave +67.95 Wh in the cold model. Actual duty, conversion, braking, overload, restart and safe return must be established. No selection, no energized test and no unattended exchange. Require mechanical containment independent of the power state.

## Next validation

Check the positive mechanical capture of the drive foot, lead clearance and support under a missing post without assuming equal stiffness. Check the actual driver sequence and reach at every guard. The L21 team reports 48 early tool checks and 14 obstructed late paths, together with static bearing factor 3.990. This readback does not validate those paths, thermal margin, the drive, braking, arrest or rotary cabling. Keep any supported eye assembly independent of the full vehicle. Do not transfer the complete head on the tabletop comparison assembly. Keep a lighter yaw core, measurable braking and the low-bay layout as joint gates before another chassis revision. Preserve the expressive head, single folding arm, tray, consent-based computer assistance and authorized multi-floor survey objective.

## Replay

Use Python with CadQuery 2.7 in an expendable folder. Run the first two commands from this supplement and the third from studies/s43 of the frozen review. Use absolute paths for the arguments. The second script uses the original S43 rendering dependencies.

    python3 -B evidence.py S43_DIRECTORY L21_ZIP
    python3 -B bay43.py S43_DIRECTORY L21_ZIP EE43_ZIP
    PYTHONPATH=. python3 -B SUPPLEMENT_DIRECTORY/mounts.py SUPPLEMENT_DIRECTORY L21_ZIP

MIT for original SPARK-1 work. No manual, supplier CAD or third-party source is redistributed here.

