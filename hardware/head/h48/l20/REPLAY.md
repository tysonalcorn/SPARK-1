# L20 input control and verification

This is a digital study using original dimensions and parametric solids. The exact L19, S41 and frozen G41 ZIP digests were verified when building it. No vendor CAD, manual, photograph or application software is distributed. Source links identify dimensional references. A separate review is required before any publication. Keep the original parked and procurement files unchanged.

| Input archive | SHA-256 |
|---|---|
| SPARK-1-L19-review.zip | 7b281afe966d7d966584a2f0bd09af999d00729c67052f0a3aa4a8eab754969f |
| SPARK-1-S41-review.zip | 39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91 |
| SPARK-1-G41-frozen.zip | 945a8d8f1d6f1f5208367fa0bce4766e393c8aa8fc7ced64d73f604b588e0078 |
| Optional project renderer SPARK-1-L8-candidate.zip | 12327524ec037fc677982cfba73683a7c397f681a01a1be13060a689c7365962 |

The 178 G41 records are 96 Cradle, 56 Footing, 13 Aperture and 13 CenterSpace. The last two are mutually exclusive clearance gauges. The 348 original S41 IDs share only T_interface with Cradle. Replace that table once, leaving 443 bodies. Replacing the four land pads with the 56 Footing members yields 495. No extra ports, substitute sections or omitted posts are assumed. The original W assembly gives 54 overlaps against the 96 and the same 54 against the 495. These are the same conflicts counted in two environments. The two clearance gauges independently yield zero and six hits, without structural or tool credit. The former wall system and jacks are absent from the new assembly.

The 495-body receiver still has no load authority. G41's single-surviving-M6 case exceeds proof by about 1.72 kN in the cited lower-preload model before extra prying. The S41 corner and panel fit remain sensitive and the original plate/stop review already interferes at 0.075 mm global shift or 0.04° yaw. Neither the 8.505 kg study nor the earlier 2 kg dummy can be added to that receiver physically. The unmodified footed geometry is included for independent checks only.

## Replay

Each assembly ZIP contains order.txt and assembly.brep. Associate the solids in that order. The stage ZIP is the 100-part comparison including gauge, boundary and supplier reserves. The STEP list identifies custom and standard bodies separately from those reserves. In a scratch copy, with Python 3 and CadQuery 2.7.0 including OCP and NumPy, the geometric inputs required below are already included.

```
python3 -B mechanism.py
python3 -B tools.py
python3 -B dock.py
python3 -B sweep.py
python3 -B loads.py
python3 -B delta.py
python3 -B verify.py
```

For a full upstream reload, precede those steps by running init.py with the verified L19 path, then receiver.py with the verified G41 and S41 paths in that order. The optional view.py and view-dock.py take the verified project L8 path and use the original rasterizer, Pillow, DejaVu Sans and g++ with C++17. Do not run an unverified external file. The primary checks work without network access.

The export check compares adaptive volumes and validity of 104 STEP and BREP solids including the detached disc, two wire gauges and 101 part-exchange items. The maximum volume difference is below 0.00002 mm³. Positive-volume intersections after bounds rejection use a 0.00001 mm³ threshold, or 0.000001 for the dock. A cleared face test can include nominal touching parts, simplified thread gauges and envelopes. Static digital fit grants no tolerance, safety, power or handling credit. The visual material colors make bearing, motor and shaft roles readable. No lens, emissive or optical performance has been tested.

For byte-level verification, extract the package to a fresh directory. From its extracted root run verify.py with the supplied outer ZIP and external CSV manifest paths in that order. This checks all members and nested archive CRCs. Replay ZIP headers and export dates may differ. Preserve the original archive digest and compare IDs, row counts and numerical outputs separately.
