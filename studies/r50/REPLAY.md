# Replaying the R50 checks

These are original SPARK-1 engineering checks under the project's MIT terms. External component and software references identify sources only. The independent report contains no manufacturer files, printer profiles, G-code, historical user data or powered controls. S46 is a research variant. Keep procurement and movement on hold.

## Inputs

The original ZIPs remain unchanged. [inputs.csv](inputs.csv) pins the five archive streams and 528 files, including the EE47 body companion. The file list covers only the study inputs. An earlier S09 rendering was viewed for qualitative continuity. It is unnecessary for the calculations and excluded from redistribution here.

Use a new work directory. Put this review's contents in a folder named report. Place the original archives in a sibling directory named input. Extract each into its sibling folder named in the study column while preserving relative paths and raw bytes.

| Archive | Sibling folder |
|---|---|
| SPARK-1-S46-review.zip | S46 |
| SPARK-1-G46-frozen.zip | G46 |
| SPARK-1-EE47-review.zip | EE47 |
| SPARK-1-EE47-body.zip | body |
| SPARK-1-L25-review.zip | L25 |

From report use the commands below. The reference run used Linux, Python 3.12.16, CadQuery 2.7.0 and cadquery-ocp 7.8.1.1.post1. Use ordinary Python assertions. Work on an analysis copy because service.py regenerates controller-replay.csv. Native and exchange geometry imports can take several minutes. Reference console reports are stored as the matching .txt files. Floating point differences should be assessed against dimensions and clearances. A zero common volume alone cannot prove clearance.

```sh
sha256sum -c SHA256SUMS
python3 -B check_inputs.py
python3 -B branch.py
python3 -B mass.py
python3 -B power.py
python3 -B arm.py
python3 -B drive.py
python3 -B interface.py
python3 -B service.py
python3 -B shell.py
python3 -B panels.py
python3 -B neck.py
python3 -B routes.py
python3 -B witness.py
```

## Interpretation

The read-only GitHub Git data check read main, research/r49-reviewed-studies, its commit and its complete recursive tree. [branch.json](branch.json) contains only the relevant public identities. [remote.csv](remote.csv) holds every remote object below the root. [expected.csv](expected.csv) is the previous reviewed candidate manifest with SHA-256 and Git blob IDs. The verifier recomputes the directory tree in Git ordering from the remote mode and object data and compares all names, lengths and IDs to the local proposal. It does not download all remote file content. No GitHub changes are needed for replay.

The energy tests reconstruct marked subsets from the frozen phase and component tables. The CAD analysis imports original solids, preserving count and order. Assembly and service challenges are selected static or translated cases. The mass sensitivity keeps alternatives separate. The costs are original study extensions, with unpriced and non-installed items excluded. Recorded slicer times and consumption come from the supplied tables. The mesh analysis independently checks dimensions, volume, closure and correspondence. No machine, site, workstation, controller or battery was contacted.

For a later compact distribution, keep all logical paths and SHA-256 values. Recover repeated files from the same bytes or exact pinned public content. Pack a single large CAD file in a standard ZIP where it fits. Use indexed successive byte ranges for larger containers. Require every stored object below 4,400,000 bytes, independent extraction and complete archive replay. No distribution is staged or authorized by this report.

