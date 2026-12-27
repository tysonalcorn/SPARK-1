<!-- SPDX-License-Identifier: MIT -->
# R69 · two S64 interference witnesses

The optional geometry selection supplies both files under `S64/studies/s64/exchange`. The text selection carries only their inspection evidence. These two original project exports match the frozen S64 members byte for byte. Inspect `swing90.step` and `grip25.step` as failure evidence. Neither is an assembly or operating instruction. No physical fit, powered test or door operation was demonstrated.

| S64 exchange member | Bytes | SHA-256 |
| --- | ---: | --- |
| swing90.step | 165331 | `c97771dadbe319027c674a4e215ed4fb6f19011ee47beba5b588f13cb29498b8` |
| grip25.step | 878107 | `c145217b77e5a30bae860aae5929129dd731246fd6bca4d05dae8d6d1dd9b3e1` |

Run `python3 -B publiccad.py DIRECTORY` with both files together or in its `exchange` subdirectory. CadQuery 2.7.0 and its Open CASCADE binding reproduced these results. The optional `--text-only` check uses the standard library and skips geometry.

* **swing90** has 10 valid solids. At 90° opening with a horizontal handle, both jaws miss the near lever by 4.119 mm and the palm overlaps it by 454.266 mm³. The leaf, two walls and four hardware gauges are synthetic.
* **grip25** has 22 valid solids. With Ø25 mm, 30° depression, zero skew and a 42 mm aperture setting, the two jaw overlaps are 64.4760 and 64.4759 mm³. Palm clearance is 9.5 mm. This separate wrist-local pose omits the door. Neither result predicts compliant contact forces or a continuous path.

## Provenance and exclusions

S64 MIT sources `arm.py`, `kin.py`, `door.py` and `witness.py` select and pose project parts and construct test primitives. The 21 hand IDs occur in S50’s arm ledger. The S50 source register describes original approximations. S64’s host matched the S63-P archive SHA-256 `3b36a52306abe9d99c05eda0a2c08c08996ba096f299ff05ab58edf9919337ff`. A separate local comparison against that host matched face counts, areas and volumes of all 21 hand parts and the three repeated in swing90. The G44 palm is a 118 × 29 × 55 mm block. Only planar and cylindrical faces were present.

Inspection of the 3,360 and 17,492 records found generic exporter strings, timestamps and placeholder authorship. No identifying details, executable content, attachment, external reference or supplier model was evident. These checks support source attribution but cannot establish title. Host inputs, archives, unrelated exchanges and supplier assets are excluded. Recheck changed bytes before distribution.
