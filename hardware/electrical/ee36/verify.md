# Reproducing the EE36 study

All packaged work is original design analysis for review. Retain the project's MIT license for original work. Supplier references are links only. No manufacturer CAD, drawings, code, screenshots or manuals are included. The local study archive is the complete handoff. Do not merge working directories. No edits to the canonical register or repository are required. Compare the staged deltas before any future consolidation.

## Replay

Use Python 3.11+ with assertions enabled. Study arithmetic and reconciliation need only the standard library. The three geometric checks used CadQuery 2.7.0 and NumPy. Run in a fresh output directory with the study folder as the working directory. Substitute paths to the matching original study results. Each generated output directory must be absent first.

```sh
python3 -B study.py numeric
python3 -B reconcile.py numeric "$S36" bridge
python3 -B access.py "$S36" pack
python3 -B routing.py "$S36" tails
python3 -B port.py "$G37" port
```

- S36 is the original integrated results directory containing Fixed.zip, installed.csv, hardware.csv, leads.zip, energy.csv, mass.csv and mission.csv. G37 is the reviewed results directory containing benchX and portsX2 ZIPs and CSVs. Scripts check the exact input hashes. The BREP member order and bounds are checked against 2,233 entries in S36. The removable carrier is a separate 49 to 67 solid comparison. No overlapping system is counted twice. If a digest changes, establish revision identity before comparing. Compare generated names to the corresponding CSV in this directory. Delta is maintained separately.
- [Reconciliation](bridge.csv) independently debits the S36 segment powers and matches all six durations. S36 uses the G37 110 kg, 50 mm offset, 90% share challenge and the earlier 70.647 or 132.059 W service rail. Updating the latter for L12 yields **1,080.99 Wh** delayed. The native EE36 mass and sharing assumptions change that by −0.22 Wh. Both fail for slow restarts. S36's separate mass comparison ranges 73.922–95.180 kg with lateral offsets −38.118 to −17.010 mm. It explicitly leaves real wheel and restraint mass open. Do not add the G37 8 kg challenge to this range or treat either as a weighed vehicle.
- 112 itinerary cases include alternative route bounds, separate delay locations, source voltage and resistance sensitivities, grant duty and one or two starts. Two-start grids in mission.csv use a 12/12 split. Use staging.csv for the alternative hub search and balanced.csv for the **13/11** recommendation. Phase records detail the delayed 42 V examples. Energy and electrical bits are arithmetic screens only. Each release field is zero. A complete independent review must cover the whole system and independent fault paths.
- CAD comparisons use solids and analytic boxes. An assumed moving rectangular guard is extended over its full translation. A positive volume above 0.00001 mm³ is a clash in the S36 box screen. Zero distance can still indicate contact. X2 uses actual torus and cylinder cable probes, plus housing bounds. These scripts do not mesh deformable cables, predict contact forces, certify electrical safety, simulate human access, or replace a vendor model.
- The mission is synthetic. Lab, customer and workstation data are excluded. Preserve floor plus room IDs across revisits, report unavailable rooms, leave incomplete transfer marked incomplete, and maintain operator scope, physical stop and explicit local export approval. Software is deferred.
