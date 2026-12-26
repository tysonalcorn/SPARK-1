# R46 and R47 · Offline source restoration

Research only. Read the [decision and corrections](../README.md) before interpreting the frozen reports. The [member map](sources/members.csv) lists all 845 inputs in source archive order. A file that repeats another study is stored only once. `self` means this candidate, including the 76-file parent inventory. The main register, installed reference and project README are unchanged. The two branch-level inventory files cover this research branch.

## Recreate original files

Use unmodified public checkouts of the candidate and these predecessor commits in separate directories. Disable line-ending conversion. Pass the three earlier directories in the order shown.

1. [R39](https://github.com/tysonalcorn/SPARK-1/tree/242759aabd9d43e75986785785afe4fbe366af1d) supplies [the L20 comparison ledger](https://github.com/tysonalcorn/SPARK-1/blob/242759aabd9d43e75986785785afe4fbe366af1d/hardware/head/h48/l13/results/old.csv).
2. [R44](https://github.com/tysonalcorn/SPARK-1/tree/7093402d2629b4ead178030757c29a369f8724f4) supplies S39 and S40. Retain its [caption and filament origin corrections](https://github.com/tysonalcorn/SPARK-1/tree/7093402d2629b4ead178030757c29a369f8724f4/studies/r44).
3. [R45](https://github.com/tysonalcorn/SPARK-1/tree/eb71c6e28cead6dc743a9f61861e82b07802c733) supplies S41 and repeated head inputs. Its L19 public subset remains separate.

From the candidate repository root use Python 3.12 with zlib 1.4 or a byte-compatible build. Replace the capitalized arguments with paths. Choose a new directory outside all checkouts.

```sh
python3 -B studies/r47/restore.py R39 R44 R45 NEW_OUTPUT
```

The helper reads only pinned local inputs, verifies the original hashes and packing order and refuses to overwrite existing output. It rebuilds the [12 containers](sources/archives.csv) and verifies their exact bytes. A different deflater may produce different ZIP bytes. Keep the digest checks intact. It creates a working copy for each independent review and its inputs, including public S30 CAD from commit [111f0800](https://github.com/tysonalcorn/SPARK-1/tree/111f0800b9665d278829ec153df25a1536158e7b/cad). No study program runs automatically.

## Replay the reviewed evidence

Use the new scratch directory as the working directory for each line. Keep Python assertions enabled. These are local engineering calculations only. Some scripts replace scratch result files.

```sh
(cd r46 && python3 -B power/check.py)
(cd study/trade && python3 -B compare.py)
(cd r47 && python3 -B combined.py && python3 -B power/check.py)
(cd study/studies/g43 && python3 -B verify.py)
```

Rehearsal matched the first four numerical summaries and verified 41 G43 tables with 7,492 rows. See the [R46](../r46/README.md) and [R47](README.md) geometry replay notes for CadQuery 2.7.0 and OCCT. The supplied table replay is distinct from regenerating every solid. S43 is the superset of S42, using the same 178 files. Both packets are reconstructed. The L21 local S43.zip is the intermediate coexistence assembly. The paired S43 body and L21 integration are mutually exclusive.

* In the new folder, `inputs/` contains 12 original archives, two public S30 files and four G43 coupon inputs. The helper verifies all twelve G43 input references. The EE43 provisional references resolve against `study/studies/g43/results`. Use the hash in the source study when checking any other dependency.
* The original R46 `verify.py` entry point additionally audits a historical R45 delivery wrapper, outside this branch. Skip that standalone packaging check unless the exact wrapper is available. The R46 engineering checks import its reader without invoking that entry point. The [326 saved public file IDs](../r46/remote.csv) describe tree `530ce1a7ae57d82892543114cc39e1853bc69f11`. The restoration process uses pinned public study files directly.
* Head studies and addendum are under `study/l20`, `study/l21` and `study/s43-l21`. L20 and EE42 optional upstream regeneration may also require earlier review archives. Several renderers use C++17, Linux fonts and a historical L8 input. Those dependencies are outside the twelve-container replay. Do not substitute a reduced public container for an original digest. Published geometry and reviewed output tables remain inspectable independently.
* The S43 and G43 scripts use relative sibling paths. Their restored copies are under `study/studies`. The duplicated L21 peer filenames and nine relative links in two frozen READMEs have their original layout here. See [mapped browsing links](../README.md) in the source tree.
* The [R47 cowl suggestion](EXTERIOR.md) is a preliminary independent shape study using embedded datums. Check it separately. There is no later assembly, printer project or fit approval in this package.

Historical statements about publication, review status and alternate designs are preserved for traceability. They do not authorize building, handling, operating or purchasing the hardware.
