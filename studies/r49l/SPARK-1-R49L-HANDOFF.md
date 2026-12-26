# SPARK-1 • R49L independent addendum

**Advance only the inspection panel concept for design revision. Keep the head locked and externally supported in any future fixture design.** No fabrication, home service, lift, charging, powered release, purchase or operating approval. The L24 assembly retains the S45 host. It does not represent an integrated G46 or EE46A machine. This addendum qualifies the earlier R49 brake-mass comparison.

## What changes the decision

1. **Guard gap.** The four annular material bands in the drawing are present without a missing volume. A 1.60 mm straight probe is blocked in the nominal 1.00 mm radial-entry gap and after +0.45 mm axial opening. Re-centering the probe between faces narrows the threshold bracket. At +0.59 mm the probe is still blocked. At +0.61 and +0.65 mm it reaches the rotating inner clamp from all four tested headings. The +0.65 mm result reproduces the separate threshold.csv witness at world Z980.525. The uncentered probe.csv alone would miss this exposure. At nominal, Ø0.98 mm reaches the clamp. At +0.45 mm, Ø1.43 mm reaches it. The planned 0.55–1.45 mm loaded gap requires runout, deflection, thermal, debris and single-fault evidence. It cannot be credited as hair or cable protection. Preserve positive exclusion and an independent mechanical restraint.
2. **Mass.** The 678 installed rows sum to 6.080165 kg. The 0.929 kg middle provisions bring it to 7.009165 kg plus 0.20 kg remote. The 3.685257 g steel band at Z907.5 is already in the 842.693249 g rotor. The earlier electrical snapshot differs in this single mass row. Keep **one** brake kit and the 128.153 g extra mass reserve until a controlled drawing resolves conflicting references. With that allowance and the revised rotor use **103.016812 and 103.446812 kg** for the EE46A sensitivities. Without it the alternate figures are 102.888658 and 103.318658 kg. No delivered mass is established.
3. **Brake and bearing.** The conditioned 4 N·m minimum exceeds 1.65 N·m stationary demand by a factor of 2.42. It cannot be considered an independent arrest. At the study shock of 4.5 g per horizontal axis and worst heading, even the represented 3.242327 kg rotating group at 20.955 mm horizontal eccentricity demands 4.240 N·m. Equality occurs at 19.768 mm under that assumption, with no margin. The high allocation at 70.71 mm eccentricity requires 19.767 N·m. Its precision bearing screen falls from 3.386 to 2.867 as load height rises from 1,086.5 to 1,130 mm. The assumed hard-stop and moment couple reach 4.43 kN at a sector. Verify the actual bearing seats, failure load path and compliant arrest independently of the brake.
4. **Heat.** The cited 1.56 N·m continuous comparison at 85 °C is below 1.65. The sensitivity gives 6.13–6.82 A RMS and 38–64 W resistive loss. The 3.5 W release sensitivity in the load replay is optimistic. At 14 W full brake release the same single-node 40 to 85 °C budget requires at most 0.86 or 0.58 K/W before controller, core and other losses. No motor duty or stationary hold is qualified.

## Access and assembly

Replaying the installed 2,033-solid set, all 148 panel positions and 40 radial tool gauges clear when omitting only the relevant screws and the moving solid. The nominal 380 mm exterior travel is a space requirement. The 128 smaller drift samples at 2 mm travel or more clear. Six of the 32 larger drift samples intersect.

**Control the first millimeter.** I added 80 early travel cases at 0, 0.25, 0.5, 1 and 1.5 mm with both signs of 0.45 mm lateral and vertical drift and coupled 0.12° rotations. The four panels contact their own boss in 23 cases. Seven occur at seating, eight each at 0.25 and 0.5 mm. None occurred at 1 or 1.5 mm in this set. Panel 0, negative lateral and vertical drift at +0.5 mm travel, gives 18.13 mm³ overlap with J24_boss0. These are imposed misalignments and the boss may self-locate the panel. The evidence does not support free angular withdrawal. Retain an independently supported straight guide through disengagement and reseating. Verify pickup, fastener capture, force, alignment and wear before allowing removal.

Eight deposited-mesh inputs match hashes and paired edges. The recorded 30,985 s and 255.16 g are offline estimates with a minimum reported 46.019 mm edge reserve. The mesh checks do not establish printer clearance or mechanical performance. The 19 order comparisons are excluded from the installed BOM. They map exactly 52 distinct changed occurrences. The 1,981 retained IDs match earlier bounds. Against the revised portion alone, all 84 imported S45 before-shoulder positions cleared the 39 changed items included in this staging. The crown, four doors and eight removable door screws were absent. This complements the earlier S45 checks but does not cover a full plinth insertion or prove the entire installation path.

The two stripped-stage M5 screws at X±72 and Y−125 pass 53 mm axial-X approach envelopes and the seat test at the specified preparation stage. Rear entry along −Y strikes R9 at both Z899 and 905. Only 1,371 modeled solids are retained for this check. The driver, controlled screw pickup, captive cover handling, separate restraint, lead retention and full assembly sequence require validation. The sweep does not establish hand room or a safe loaded service operation.

## Sources and reproduction

[Kendrion catalog p. 8](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/brochure-spring-applied-brake-servo-slim-line.pdf#page=8) gives 530 g **including** hub and 100 ms opening for SL 500 size 09. [Operating instructions p. 42](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating-Instructions-spring-applied-brake-servo-slim-line-BA-SL-500..A00-01-2023.07.pdf#page=42) give 530 g **without** hub and 50 ms. Both list 15 ms closing under stated conditions. For planning preserve the slower opening, verify actual application and suppression, and never treat closing time as a measured stop. The inspected document digests are 4061b3de62db96d27644fda3f1c36c05f835b48f0730e4ebddbac9b17ef64d79 and c6cb4323c4da28b6269b9b201d42e674b57bae199838bf9329ce241f9e6362a69 respectively. Other rated inputs are from L24 BRAKE.md. No supplier file is redistributed.

Tested on Linux, Python 3.12, CadQuery 2.7.0 and NumPy 2.3.5. Use the sibling folders below, with the evidence extracted in SPARK-R49L-review. Retain the frozen sources separately. Code verifies digests before use. External inputs are excluded from the evidence. Verify SHA256SUMS before recreating any CSVs in a working copy.

- SPARK-1-L24-review/SPARK-1-L24-review.zip, a73fca1ec8e82d836b8e1b8a1d322f4b5fe50d1e98f7102de4f124d52d7a08ce
- SPARK-1-L24-review/SPARK-1-L24-FILES.csv, 7d84a531328560958b18f213e7fd4207ffdd7cddcf0a61feb89d008a95308d76
- SPARK-R49L-review/inputs/SPARK-1-L24-G46.csv, 0a4454449f9dacfe76ccc4292495593886c77c1890586552e7341fb8dc7449e1
- SPARK-R49-independent-review/inputs contains the exact S45 and EE46A archives in the R49 inputs list.

```bash
set -e
python3 -B rotor.py
python3 -B load/check.py ../SPARK-1-L24-review/SPARK-1-L24-review.zip
python3 -B probes.py
python3 -B sweep.py
python3 -B cross.py
```

The 98 L24 members match their manifest, including 43 CSVs with 12,802 rows. STEP imports return 28 shield, 24 cartridge and 18 route solids in separate files. Rotor checks cover the revised solid and mass differences. The provisional and final serialized bodies were not all individually compared in this independent check.
