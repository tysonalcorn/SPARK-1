# Reproduce the independent checks

With Python 3.10 or later, from studies/r66 run `python3 -B report/check.py`. Use standard floating-point arithmetic with assertions enabled. This verifies the selected source CSVs using scope.csv, runs eleven offline checks and compares their output to the text receipts. No package install, network, personal files or physical device is required. A match confirms a calculation against a fixed model. It is not evidence of physical performance.

* anchor66 solves the G63 spring plane and remaining reactions, including the load lost with the right rail. door66 uses the frozen native envelope witness, a conservative handle band and a finite door leaf. It does not plan turn-in, swept arm motion or dynamic contact.
* sill66 derives an optimistic necessary grip condition through a two-height transition. hold66 separates stationary recovery from driving. transfer66 checks transfer boxes, plug envelopes, support and alignment. Dimensions in mm unless indicated. No physical clearance claim.
* energy66 integrates time, power and reserve in route order and evaluates the voltage model. The 6-on 4-off example is a hypothetical duty clock, not an established motor limit. Conditional high-root voltage outside the source current limit is diagnostic only.
* shop66 selects one set of operation hours, one currency per line and one scope. head66 checks plate geometry, early service, 1,215 response cases and arrest sensitivities. Its smaller impulse example uses inherited L42 values. The final matrix uses L43. No head brake is qualified.
* budget66 keeps common stock, allowances and open lines distinct. match66 reconciles travel, detached supports, reach and head replacements, includes the host tools and reports submitted stationary counts. The full S61 stationary optimizer is not included.

* width66 cross-checks G64 wheelbase and width without changing the previous G63 model. It independently solves support reaction limits, uses submitted width extrema and compares costs. See [the matched comparison](width66.md).

## Optional geometry verification

The following CadQuery 2.7 scripts are offline and require the project-native studies in sources.csv, excluded from this text selection. The portable checks use the reported witnesses and cannot regenerate native geometry from the CSVs alone. Run in the report directory with original model paths substituted and compare stdout against each witness.

```text
python3 -B width66.py G64_ORIGINAL_ARCHIVE --cad         -> width66native.txt
python3 -B cad66.py G63_ORIGINAL_ARCHIVE                 -> band66.csv
python3 -B bxr66.py S61_CORNER_NATIVE                    -> bxr66.txt
python3 -B draw66.py S61_ASSEMBLY_NATIVE EE65_ARCHIVE    -> draw66.txt
```

S61_CORNER_NATIVE and S61_ASSEMBLY_NATIVE are respectively studies/s61/out/corner.zip and studies/s61/out/S61-C.zip from the original S61 study. These are project-authored solids and conditional dimensional witnesses. The latter two checks are sensitivity overlays, not issued parts. No third-party model or additional replay context is required. The exact frozen source digests, included member identities and exclusion register define the scope. All code is calculation or geometry inspection only.

