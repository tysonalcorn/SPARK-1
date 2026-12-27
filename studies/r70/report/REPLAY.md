# Offline review instructions

Use Python 3.11 or newer with assertions enabled. From the R70 study directory run

```sh
python3 -B report/check.py
```

This validates all selected frozen input hashes and compares deterministic numeric outputs with the committed text reports. No Git, network, hardware interface or additional Python package is needed for these arithmetic checks. Run the [three CAD checks](../GEOMETRY.md) separately with CadQuery 2.7.0.

| Replay | Independent computation and boundary |
|---|---|
| [price70](price70.py) | Rebuild the per-configuration EE70 price ledger and G69 replacement math. Preserve currencies, source assumptions and unresolved scopes. |
| [shaft70](shaft70.py) | Check overhung force, source correction, coast distance and release coil comparison. Motor and brake ratings are not demonstrated system capacities. |
| [lip70](lip70.py) | Eliminate contact reactions analytically and intersect allowed half-planes. Compare 120 grouped results, then vary mass at fixed geometry. |
| [grip70](grip70.py) | Bisect uncapped necessary grip bounds. Balance may require a positive wheel torque after a fault. |
| [turn70](turn70.py) | Resolve the 120 angled pull increments and reconstruct all 30 G69D envelopes from S65 poses. |
| [swing70](swing70.py) | Integrate 30 relaxed heading envelopes independently, check the endpoint intervals, reported obstructions and closing geometry. |
| [tool70](tool70.py) | Compute wrist moments with and without a brake allowance, split tool lots and verify replacement mass. |
| [packs70](packs70.py) | Integrate modeled phase energy on both rails and enumerate break positions in a 24-room scenario. |
| [screen70](screen70.py) | Verify nominal packaging arithmetic, count stop failures and compare supply budgets. |
| [neck70](neck70.py) | Check radial contact order, limited versus seized drive, opposed reactions, pulse pickup, mass and head price ranges. |

Inputs in [scope.csv](../scope.csv) are mapped to the exact [frozen source ZIP digests](../sources.csv). The original archive names identify evidence, not additional downloads required to run these checks. Earlier byte duplicates are credited to prior paths where known. The full host interactions, panel production records, actual materials, supplier installation, connector life, braking response, slipping torque and sensing require evidence beyond these tables. Counted scene records are distinguished from the selected geometry independently reimported. Nothing here is firmware or a live trial.
