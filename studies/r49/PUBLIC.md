# Frozen sources and replay

[Study index and corrections](../README.md) · [Source archives](sources/archives.csv) · [Every member](sources/members.csv) · [Independent checks](COMMANDS.md) · [L24 addendum](../r49l/SPARK-1-R49L-HANDOFF.md)

Original research is under the [project MIT license](../../LICENSE). Supplier data are cited design inputs. Their CAD, manuals and printer profiles are excluded. No robot, tool or machine actions are part of restoration.

## Recover compact exchanges and image pairs

Use the [packed asset index](#packed-asset-index) to download an individual file. Each ZIP contains exactly one complete STEP or BREP under its original basename. The two S45 PNGs have byte ranges in ascending order. Join each image’s 001 and 002 files without delimiters. No conversion or image resampling is involved. [storage.csv](storage.csv) lists physical and reconstructed lengths, part order and both sets of SHA-256 values.

To automate this process from the root of this checkout with standard Python, run the command below. It needs no earlier checkout and writes to a new sibling directory. It verifies the parts and recovered outputs and preserves paths relative to the repository root.

    python3 -B studies/r49/restore.py --assets ../SPARK-R49-assets

In [members.csv](sources/members.csv), candidate_path is the logical location. Look it up in storage.csv for compact assets. An unlisted location is a directly readable file under the recorded ref. Use the second command below instead for the full study directories and exact source archives.


## Restore the full layouts before following the original relative links

The original archives reference common files by local names. To avoid republishing identical CAD and large tables, this branch stores each unique new payload once. The cross-reference below gives the actual location of every alias. A few frozen links only resolve after restoration. In particular, S45’s collar and L23’s draft are the same bytes as [L24’s earlier input](../../hardware/head/h48/l24/L23-draft.zip).

Use an unmodified checkout and a separate checkout of [R48 at c4f210e](https://github.com/tysonalcorn/SPARK-1/tree/c4f210eb489f3f927f8636acbfae4317d58f45b8) named SPARK-R48. From this branch’s root, choose an unused sibling output directory and run the offline standard-library script. Keep original line endings. Use Python 3.12 with zlib 1.4 to reproduce compression.

    python3 -B studies/r49/restore.py ../SPARK-R48 ../SPARK-R49-replay

The script verifies source member digests and checks seven reconstructed archive byte streams against their original SHA-256 values before writing. The output contains original ZIPs under archives, studies in directories named for their revisions and the two review folders with public inputs. Keep the output separate from production and use a working copy when generating data.

## Available checks

* Verify both review directories with `sha256sum -c SHA256SUMS`. In SPARK-R49-independent-review, `python3 -B branch.py` checks the captured R48 inventory and `python3 -B architecture.py` checks the revised bay bounds. The skin, sequence, lift, comparison, mass, arm and wheel checks in COMMANDS.md have public inputs. Use the listed CadQuery environment when needed. The SPARK-R49L-review handoff provides its own commands.
* The earlier EE46 review, its manifest, and its two separate internal replay bundles are outside this release. The included R49 inputs.csv records their digests. Consequently R49 inventory.py, contact.py, transfer.py, supplement.py, power/recheck.py and power/supplement.py and EE46A’s complete generator replay require additional files. The recorded outputs are available. EE46A’s standalone table verification needs no external robot connection. Never interpret recorded output as physical qualification.
* Earlier engineering generators may require separate inputs listed by their authors. Consult the [R48 guide](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/r48/PUBLIC.md). R49L supersedes the original brake assumption. Do not combine the configurations or sum their price comparisons.

## Shared and prior locations

| Source | Original member | Canonical bytes |
|---|---|---|
| L24 | `L23-eye.csv` | [R48 · hardware/head/h48/l22/eye.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/eye.csv) |
| L24 | `L23-profiles.csv` | [R48 · studies/s44/slice/profiles.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/s44/slice/profiles.csv) |
| L24 | `core.py` | [R48 · hardware/head/h48/l22/core.py](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/core.py) |
| L24 | `rear.txt` | [R48 · hardware/head/h48/l22/exit.txt](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/exit.txt) |
| L24 | `rotary.brep` | [R48 · hardware/head/h48/l22/rotary.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/rotary.brep) |
| L24 | `rotary.txt` | [R48 · hardware/head/h48/l22/rotary.txt](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/rotary.txt) |
| L23 | `EE45-peak.csv` | [R48 · hardware/electrical/ee45/results/peak.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/electrical/ee45/results/peak.csv) |
| L23 | `EE45-phase.csv` | [R48 · hardware/electrical/ee45/results/phase.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/electrical/ee45/results/phase.csv) |
| L23 | `L21-mass.csv` | [shared · hardware/head/h48/l24/L21-mass.csv](../../hardware/head/h48/l24/L21-mass.csv) |
| L23 | `L22-bearing.csv` | [R48 · hardware/head/h48/l22/bearing.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/bearing.csv) |
| L23 | `L22-bench.zip` | [R48 · hardware/head/h48/l22/bench.zip](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/bench.zip) |
| L23 | `L22-brake.csv` | [R48 · hardware/head/h48/l22/brake.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/brake.csv) |
| L23 | `L22-centres.csv` | [R48 · hardware/head/h48/l22/centres.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/centres.csv) |
| L23 | `L22-joint.zip` | [R48 · hardware/head/h48/l22/joint.zip](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/joint.zip) |
| L23 | `L22-mass.csv` | [R48 · hardware/head/h48/l22/mass.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/mass.csv) |
| L23 | `allowance.csv` | [shared · hardware/head/h48/l24/L23-allowance.csv](../../hardware/head/h48/l24/L23-allowance.csv) |
| L23 | `bench.zip` | [shared · hardware/head/h48/l24/L23-bench.zip](../../hardware/head/h48/l24/L23-bench.zip) |
| L23 | `branches/revised_tray0.brep` | [R48 · studies/g44/results/revised_tray0.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_tray0.brep) |
| L23 | `branches/revised_tray0.csv` | [R48 · studies/g44/results/revised_tray0.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_tray0.csv) |
| L23 | `branches/revised_tray6.brep` | [R48 · studies/g44/results/revised_tray6.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_tray6.brep) |
| L23 | `branches/revised_tray6.csv` | [R48 · studies/g44/results/revised_tray6.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_tray6.csv) |
| L23 | `branches/revised_usb0.brep` | [R48 · studies/g44/results/revised_usb0.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_usb0.brep) |
| L23 | `branches/revised_usb0.csv` | [R48 · studies/g44/results/revised_usb0.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_usb0.csv) |
| L23 | `branches/revised_usb6.brep` | [R48 · studies/g44/results/revised_usb6.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_usb6.brep) |
| L23 | `branches/revised_usb6.csv` | [R48 · studies/g44/results/revised_usb6.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/revised_usb6.csv) |
| L23 | `branches/view_button1371.6.brep` | [R48 · studies/g44/results/view_button1371.6.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_button1371.6.brep) |
| L23 | `branches/view_button1371.6.csv` | [R48 · studies/g44/results/view_button1371.6.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_button1371.6.csv) |
| L23 | `branches/view_park.brep` | [R48 · studies/g44/results/view_park.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_park.brep) |
| L23 | `branches/view_park.csv` | [R48 · studies/g44/results/view_park.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_park.csv) |
| L23 | `branches/view_pull0.brep` | [R48 · studies/g44/results/view_pull0.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_pull0.brep) |
| L23 | `branches/view_pull0.csv` | [R48 · studies/g44/results/view_pull0.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_pull0.csv) |
| L23 | `branches/view_push20.brep` | [R48 · studies/g44/results/view_push20.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_push20.brep) |
| L23 | `branches/view_push20.csv` | [R48 · studies/g44/results/view_push20.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_push20.csv) |
| L23 | `branches/view_tray0.brep` | [R48 · studies/g44/results/view_tray0.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_tray0.brep) |
| L23 | `branches/view_tray0.csv` | [R48 · studies/g44/results/view_tray0.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_tray0.csv) |
| L23 | `branches/view_usb0.brep` | [R48 · studies/g44/results/view_usb0.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_usb0.brep) |
| L23 | `branches/view_usb0.csv` | [R48 · studies/g44/results/view_usb0.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/view_usb0.csv) |
| L23 | `centres.csv` | [shared · hardware/head/h48/l24/L23-centres.csv](../../hardware/head/h48/l24/L23-centres.csv) |
| L23 | `core.py` | [R48 · hardware/head/h48/l22/core.py](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/core.py) |
| L23 | `draft.zip` | [shared · hardware/head/h48/l24/L23-draft.zip](../../hardware/head/h48/l24/L23-draft.zip) |
| L23 | `exit.brep` | [R48 · hardware/head/h48/l22/exit.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/exit.brep) |
| L23 | `exit.txt` | [R48 · hardware/head/h48/l22/exit.txt](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/exit.txt) |
| L23 | `eye.csv` | [R48 · hardware/head/h48/l22/eye.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/eye.csv) |
| L23 | `integration.csv` | [shared · hardware/head/h48/l24/L23-integration.csv](../../hardware/head/h48/l24/L23-integration.csv) |
| L23 | `mass.csv` | [shared · hardware/head/h48/l24/L23-mass.csv](../../hardware/head/h48/l24/L23-mass.csv) |
| L23 | `mix45/loop/result/assembly.brep` | [shared · hardware/head/h48/l23/interface45/assembly.brep](../../hardware/head/h48/l23/interface45/assembly.brep.zip) |
| L23 | `mix45/loop/result/order.txt` | [shared · hardware/head/h48/l23/interface45/order.txt](../../hardware/head/h48/l23/interface45/order.txt) |
| L23 | `mix45/results/panel-delta.csv` | [shared · hardware/head/h48/l23/mix45/add.csv](../../hardware/head/h48/l23/mix45/add.csv) |
| L23 | `neck.py` | [shared · hardware/head/h48/l24/neck.py](../../hardware/head/h48/l24/neck.py) |
| L23 | `profiles.csv` | [R48 · studies/s44/slice/profiles.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/s44/slice/profiles.csv) |
| L23 | `rear.brep` | [shared · hardware/head/h48/l24/rear.brep](../../hardware/head/h48/l24/rear.brep.zip) |
| L23 | `rear.txt` | [R48 · hardware/head/h48/l22/exit.txt](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/exit.txt) |
| L23 | `reliefs.zip` | [R48 · hardware/head/h48/l22/reliefs.zip](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/reliefs.zip) |
| L23 | `rotary.brep` | [R48 · hardware/head/h48/l22/rotary.brep](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/rotary.brep) |
| L23 | `rotary.txt` | [R48 · hardware/head/h48/l22/rotary.txt](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/rotary.txt) |
| L23 | `s44-growth.csv` | [R48 · hardware/head/h48/l22/s44-growth.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/s44-growth.csv) |
| L23 | `s44-module.csv` | [R48 · hardware/head/h48/l22/s44-module.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/hardware/head/h48/l22/s44-module.csv) |
| L23 | `s44-ref.csv` | [R48 · studies/s44/results/L22-transfer.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/s44/results/L22-transfer.csv) |
| S45 | `studies/s45/collar/S45-visibility.csv` | [shared · hardware/head/h48/l23/S45-visibility.csv](../../hardware/head/h48/l23/S45-visibility.csv) |
| S45 | `studies/s45/collar/draft.zip` | [shared · hardware/head/h48/l24/L23-draft.zip](../../hardware/head/h48/l24/L23-draft.zip) |
| S45 | `studies/s45/collar/finish.zip` | [shared · hardware/head/h48/l23/finish.zip](../../hardware/head/h48/l23/finish.zip) |
| S45 | `studies/s45/common.py` | [shared · hardware/head/h48/l23/mix45/common.py](../../hardware/head/h48/l23/mix45/common.py) |
| S45 | `studies/s45/kit.py` | [shared · hardware/head/h48/l23/mix45/kit.py](../../hardware/head/h48/l23/mix45/kit.py) |
| S45 | `studies/s45/load/add.csv` | [shared · hardware/head/h48/l23/mix45/add.csv](../../hardware/head/h48/l23/mix45/add.csv) |
| S45 | `studies/s45/load/cases.csv` | [shared · hardware/head/h48/l23/mix45/cases.csv](../../hardware/head/h48/l23/mix45/cases.csv) |
| S45 | `studies/s45/load/keel.csv` | [shared · hardware/head/h48/l23/interface45/centroids.csv](../../hardware/head/h48/l23/interface45/centroids.csv) |
| S45 | `studies/s45/loop/result/added.csv` | [shared · hardware/head/h48/l23/interface45/added.csv](../../hardware/head/h48/l23/interface45/added.csv) |
| S45 | `studies/s45/loop/result/assembly.brep` | [shared · hardware/head/h48/l23/interface45/assembly.brep](../../hardware/head/h48/l23/interface45/assembly.brep.zip) |
| S45 | `studies/s45/loop/result/centroids.csv` | [shared · hardware/head/h48/l23/interface45/centroids.csv](../../hardware/head/h48/l23/interface45/centroids.csv) |
| S45 | `studies/s45/loop/result/order.txt` | [shared · hardware/head/h48/l23/interface45/order.txt](../../hardware/head/h48/l23/interface45/order.txt) |
| S45 | `studies/s45/loop/result/removed.csv` | [shared · hardware/head/h48/l23/interface45/removed.csv](../../hardware/head/h48/l23/interface45/removed.csv) |
| S45 | `studies/s45/loop/result/removed.txt` | [shared · hardware/head/h48/l23/mix45/loop/result/removed.txt](../../hardware/head/h48/l23/mix45/loop/result/removed.txt) |
| S45 | `studies/s45/print/orientation.csv` | [shared · studies/s45/print/alt-orientation.csv](../../studies/s45/print/alt-orientation.csv) |
| S45 | `studies/s45/print/profiles.csv` | [R48 · studies/s44/slice/profiles.csv](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/s44/slice/profiles.csv) |
| S45 | `studies/s45/results/action.csv` | [shared · hardware/head/h48/l23/mix45/action.csv](../../hardware/head/h48/l23/mix45/action.csv) |
| S45 | `studies/s45/results/cross-option.csv` | [shared · studies/s45/results/G45-eval.csv](../../studies/s45/results/G45-eval.csv) |
| S45 | `studies/s45/results/joint.zip` | [shared · hardware/head/h48/l23/mix45/joint.zip](../../hardware/head/h48/l23/mix45/joint.zip) |
| S45 | `studies/s45/results/panel-delta.csv` | [shared · hardware/head/h48/l23/mix45/add.csv](../../hardware/head/h48/l23/mix45/add.csv) |
| S45 | `studies/s45/wheels/render.csv` | [shared · hardware/head/h48/l23/mix45/wheels/render.csv](../../hardware/head/h48/l23/mix45/wheels/render.csv) |
| S45 | `studies/s45/wheels/retire.txt` | [shared · hardware/head/h48/l23/mix45/wheels/retire.txt](../../hardware/head/h48/l23/mix45/wheels/retire.txt) |
| S45 | `studies/s45/wheels/wheel.zip` | [shared · hardware/head/h48/l23/mix45/wheels/wheel.zip](../../hardware/head/h48/l23/mix45/wheels/wheel.zip) |
| G45 | `studies/g45/input/loop.brep` | [shared · hardware/head/h48/l23/interface45/assembly.brep](../../hardware/head/h48/l23/interface45/assembly.brep.zip) |
| G45 | `studies/g45/input/loop.txt` | [shared · hardware/head/h48/l23/interface45/order.txt](../../hardware/head/h48/l23/interface45/order.txt) |
| G45 | `studies/g45/input/panel.zip` | [shared · studies/s45/results/panel.zip](../../studies/s45/results/panel.zip) |
| EE46A | `hardware/electrical/ee46a/snapshot/L23-centres.csv` | [shared · hardware/head/h48/l24/L23-centres.csv](../../hardware/head/h48/l24/L23-centres.csv) |
| EE46A | `hardware/electrical/ee46a/tables/offset_space.csv` | [shared · hardware/electrical/ee46a/tables/g46_space.csv](../../hardware/electrical/ee46a/tables/g46_space.csv) |

## Packed asset index

| Original path | Original bytes | Download |
|---|---:|---|
| `hardware/head/h48/l23/bay.brep` | 232,270 | [ZIP](../../hardware/head/h48/l23/bay.brep.zip) |
| `hardware/head/h48/l23/bay.step` | 923,868 | [ZIP](../../hardware/head/h48/l23/bay.step.zip) |
| `hardware/head/h48/l23/finish.step` | 7,489,891 | [ZIP](../../hardware/head/h48/l23/finish.step.zip) |
| `hardware/head/h48/l23/interface45/assembly.brep` | 111,696 | [ZIP](../../hardware/head/h48/l23/interface45/assembly.brep.zip) |
| `hardware/head/h48/l23/kit.brep` | 412,836 | [ZIP](../../hardware/head/h48/l23/kit.brep.zip) |
| `hardware/head/h48/l23/kit.step` | 1,359,731 | [ZIP](../../hardware/head/h48/l23/kit.step.zip) |
| `hardware/head/h48/l23/rear.step` | 58,192 | [ZIP](../../hardware/head/h48/l23/rear.step.zip) |
| `hardware/head/h48/l23/rejected-100.brep` | 206,389 | [ZIP](../../hardware/head/h48/l23/rejected-100.brep.zip) |
| `hardware/head/h48/l23/rejected-100.step` | 799,555 | [ZIP](../../hardware/head/h48/l23/rejected-100.step.zip) |
| `hardware/head/h48/l24/core24.brep` | 667,917 | [ZIP](../../hardware/head/h48/l24/core24.brep.zip) |
| `hardware/head/h48/l24/core24.step` | 2,201,275 | [ZIP](../../hardware/head/h48/l24/core24.step.zip) |
| `hardware/head/h48/l24/rear.brep` | 12,074 | [ZIP](../../hardware/head/h48/l24/rear.brep.zip) |
| `hardware/head/h48/l24/route24.brep` | 98,413 | [ZIP](../../hardware/head/h48/l24/route24.brep.zip) |
| `hardware/head/h48/l24/route24.step` | 338,403 | [ZIP](../../hardware/head/h48/l24/route24.step.zip) |
| `hardware/head/h48/l24/shield.brep` | 580,219 | [ZIP](../../hardware/head/h48/l24/shield.brep.zip) |
| `hardware/head/h48/l24/shield.step` | 1,792,414 | [ZIP](../../hardware/head/h48/l24/shield.step.zip) |
| `studies/g45/results/access.brep` | 38,471 | [ZIP](../../studies/g45/results/access.brep.zip) |
| `studies/g45/results/brake_alternates.brep` | 2,302 | [ZIP](../../studies/g45/results/brake_alternates.brep.zip) |
| `studies/g45/results/brake_alternates.step` | 13,110 | [ZIP](../../studies/g45/results/brake_alternates.step.zip) |
| `studies/g45/results/guard_set.brep` | 264,824 | [ZIP](../../studies/g45/results/guard_set.brep.zip) |
| `studies/g45/results/guard_set.step` | 799,197 | [ZIP](../../studies/g45/results/guard_set.step.zip) |
| `studies/g45/results/holder_pair.brep` | 562,422 | [ZIP](../../studies/g45/results/holder_pair.brep.zip) |
| `studies/g45/results/holder_pair.step` | 2,097,702 | [ZIP](../../studies/g45/results/holder_pair.step.zip) |
| `studies/g45/results/overview.brep` | 23,541,156 | [ZIP](../../studies/g45/results/overview.brep.zip) |
| `studies/g45/results/pod.brep` | 379,463 | [ZIP](../../studies/g45/results/pod.brep.zip) |
| `studies/g45/results/pod.step` | 1,654,256 | [ZIP](../../studies/g45/results/pod.step.zip) |
| `studies/g45/results/quarter_poses.brep` | 285,398 | [ZIP](../../studies/g45/results/quarter_poses.brep.zip) |
| `studies/g45/results/tray_pair.brep` | 522,863 | [ZIP](../../studies/g45/results/tray_pair.brep.zip) |
| `studies/g45/results/tray_pair.step` | 1,920,862 | [ZIP](../../studies/g45/results/tray_pair.step.zip) |
| `studies/s45/exchange/core-low.step` | 11,006,656 | [ZIP](../../studies/s45/exchange/core-low.step.zip) |
| `studies/s45/exchange/core-mid.step` | 25,598,514 | [ZIP](../../studies/s45/exchange/core-mid.step.zip) |
| `studies/s45/exchange/core-top.step` | 19,616,690 | [ZIP](../../studies/s45/exchange/core-top.step.zip) |
| `studies/s45/exchange/skin-low.step` | 10,196,317 | [ZIP](../../studies/s45/exchange/skin-low.step.zip) |
| `studies/s45/exchange/skin-mid.step` | 6,992,530 | [ZIP](../../studies/s45/exchange/skin-mid.step.zip) |
| `studies/s45/exchange/skin-top.step` | 8,921,448 | [ZIP](../../studies/s45/exchange/skin-top.step.zip) |
| `studies/s45/loop/result/assembly.step` | 465,264 | [ZIP](../../studies/s45/loop/result/assembly.step.zip) |
| `studies/s45/results/S45-L23-pair.png` | 6,508,957 | [001](../../studies/s45/results/S45-L23-pair.png.001) · [002](../../studies/s45/results/S45-L23-pair.png.002) |
| `studies/s45/results/S45-L23-profile.png` | 6,560,552 | [001](../../studies/s45/results/S45-L23-profile.png.001) · [002](../../studies/s45/results/S45-L23-profile.png.002) |
| `studies/s45/results/actuation.step` | 2,363,808 | [ZIP](../../studies/s45/results/actuation.step.zip) |
| `studies/s45/results/caster-set.step` | 1,731,529 | [ZIP](../../studies/s45/results/caster-set.step.zip) |
| `studies/s45/results/keel.step` | 465,283 | [ZIP](../../studies/s45/results/keel.step.zip) |
| `studies/s45/results/panels.step` | 1,851,379 | [ZIP](../../studies/s45/results/panels.step.zip) |
