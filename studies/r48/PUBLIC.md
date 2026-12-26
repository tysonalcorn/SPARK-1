# R48 source map and offline replay

[Research scope and corrections](../README.md) · [Source ZIP identities](sources/archives.csv) · [All 480 members](sources/members.csv) · [Replay inputs](inputs.csv) · [Review commands](COMMANDS.md)

The five engineering studies and independent review are original project work under the [MIT license](../../LICENSE). Supplier links and factual catalog parameters identify evidence. No permission to redistribute upstream assets is implied. Prior comparison artwork is excluded. The S44 PDF illustrates the revised CAD, including where it references earlier design goals. Historical workflow notes in the frozen material do not change the study-only scope.

## Restore before rerunning

Use an unmodified checkout of this research branch and a separate [R47 checkout](https://github.com/tysonalcorn/SPARK-1/tree/9107141694fb33ba82164342ea744df6e87f0ebb). From the root of this branch, with the R47 checkout in a sibling directory named SPARK-R47, run the following offline command. Choose a new output directory outside both checkouts.

    python3 -B studies/r48/restore.py ../SPARK-R47 ../SPARK-R48-replay

The standard-library helper checks every member and all six reconstructed ZIPs by size and SHA-256 before writing the output. The reference runtime is CPython 3.12.16 with zlib 1.4. Compressor differences can change the ZIP bytes. A digest mismatch stops restoration. Do not accept an unmatched file. The helper neither runs the studies nor controls devices.

* `archives/` contains the six original ZIPs with their frozen names. Each study directory contains the original member layout, including the local references below.
* `R48/inputs/` contains the five study archives and three external CSV manifests, under the names used by the independent review. G44's replay filename is an alias. Check [inputs.csv](inputs.csv) for its original name and digest.
* From the restored `R48/` directory, verify `sha256sum -c SHA256SUMS` and run `python3 -B verify.py`. This checks the recorded R47 identity and input files offline. Use a separate working copy for the [numerical and CAD checks](COMMANDS.md), which may rewrite result tables. Some upstream generator runs also require earlier snapshots described in the study notes and the [R47 source guide](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/r47/PUBLIC.md).
* The appearance review records comparison observations only. The earlier source images are outside this release. The digital checks do not establish print reliability, assembly, braking, sensor performance, safe battery handling or runtime.

## Exact file cross-references

455 original members are stored directly. Ten duplicate members resolve inside this checkout, one license resolves to the parent file and 14 members use the pinned R47 revision. Each row below restores the original archive path. All remaining members are listed in the [source ledger](sources/members.csv).

| Study | Original member | Exact byte source |
|---|---|---|
| L22 | `L21-desk.zip` | [R47 · hardware/head/h48/l21/desk.zip](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/hardware/head/h48/l21/desk.zip) |
| L22 | `L21-integration.zip` | [R47 · hardware/head/h48/l21/integration.zip](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/hardware/head/h48/l21/integration.zip) |
| L22 | `L21-mass.csv` | [R47 · hardware/head/h48/l21/mass.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/hardware/head/h48/l21/mass.csv) |
| L22 | `colors.csv` | [R47 · hardware/head/h48/l21/colors.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/hardware/head/h48/l21/colors.csv) |
| L22 | `ee43-narrow.step` | [R47 · hardware/electrical/ee43/results/narrow.step](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/hardware/electrical/ee43/results/narrow.step) |
| L22 | `g43-hermes.csv` | [R47 · studies/g43/results/hermes.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/g43/results/hermes.csv) |
| L22 | `palette.csv` | [R47 · studies/s43/palette.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/s43/palette.csv) |
| L22 | `r47-cowl-study.step` | [R47 · studies/r47/r47-cowl-study.step](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/r47/r47-cowl-study.step) |
| L22 | `raster.cpp` | [R47 · studies/s43/raster.cpp](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/s43/raster.cpp) |
| L22 | `s43-hermes-path.csv` | [R47 · studies/s43/results/hermes-path.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/s43/results/hermes-path.csv) |
| L22 | `s43-ownership.csv` | [R47 · studies/s43-l21/ownership.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/s43-l21/ownership.csv) |
| L22 | `s43-zones.csv` | [R47 · studies/s43/results/paired-index.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/s43/results/paired-index.csv) |
| L22 | `trade.csv` | [R47 · studies/r46/trade/ledger.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/r46/trade/ledger.csv) |
| S44 | `studies/s44/LICENSE` | [base · LICENSE](../../LICENSE) |
| S44 | `studies/s44/masswork/g43-link-map.csv` | [R47 · studies/g43/results/joint_parts.csv](https://github.com/tysonalcorn/SPARK-1/blob/9107141694fb33ba82164342ea744df6e87f0ebb/studies/g43/results/joint_parts.csv) |
| S44 | `studies/s44/masswork/growth44.csv` | [shared · hardware/head/h48/l22/s44-growth.csv](../../hardware/head/h48/l22/s44-growth.csv) |
| S44 | `studies/s44/masswork/module44.csv` | [shared · hardware/head/h48/l22/s44-module.csv](../../hardware/head/h48/l22/s44-module.csv) |
| S44 | `studies/s44/masswork/pack44.csv` | [shared · hardware/head/h48/l22/s44-pack.csv](../../hardware/head/h48/l22/s44-pack.csv) |
| S44 | `studies/s44/results/added.csv` | [shared · hardware/head/h48/l22/s44-final.csv](../../hardware/head/h48/l22/s44-final.csv) |
| S44 | `studies/s44/results/finish.zip` | [shared · hardware/head/h48/l22/finish.zip](../../hardware/head/h48/l22/finish.zip) |
| S44 | `studies/s44/results/joint.zip` | [shared · hardware/head/h48/l22/joint.zip](../../hardware/head/h48/l22/joint.zip) |
| EE44 | `hardware/electrical/ee44/results/whole.csv` | [shared · studies/s44/masswork/ee44-duty.csv](../../studies/s44/masswork/ee44-duty.csv) |
| EE44 | `hardware/electrical/ee44/results/yaw-hold.csv` | [shared · hardware/head/h48/l22/ee44-yaw.csv](../../hardware/head/h48/l22/ee44-yaw.csv) |
| EE45 | `hardware/electrical/ee45/results/joint/former57.csv` | [shared · hardware/electrical/ee45/results/former57.csv](../../hardware/electrical/ee45/results/former57.csv) |
| EE45 | `hardware/electrical/ee45/results/new-parts.csv` | [shared · hardware/electrical/ee45/results/joint/new-parts.csv](../../hardware/electrical/ee45/results/joint/new-parts.csv) |
