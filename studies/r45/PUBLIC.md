# R45 public replay

**Digital review only. No material, fabrication, handling, motion or power approval.** The [independent decisions](HANDOFF.md) apply to the frozen inputs. [README.md](README.md) records the original archival workflow. Use the procedure here with public files.

## Prepare the comparison

Use byte-preserving checkouts without line-ending conversion or text export. Keep a new output path outside the three checkouts. From the root of this research branch pass the paths to these pinned snapshots in order.

1. [R44](https://github.com/tysonalcorn/SPARK-1/tree/7093402d2629b4ead178030757c29a369f8724f4) provides the 68 earlier study files plus two review tables.
2. [R39](https://github.com/tysonalcorn/SPARK-1/tree/242759aabd9d43e75986785785afe4fbe366af1d) provides the original L13 role ledger.
3. A new scratch directory receives disposable comparison copies.

```sh
python3 -B studies/r45/prepare_public.py ../r44 ../r39 ../r45-check
cd ../r45-check/checks
python3 -B head/audit.py
python3 -B gates.py
python3 -B panel/check.py
```

Preparation and the first two comparisons use the Python standard library. The panel comparison needs CadQuery 2.7.0. Use Python 3.12 without optimization, NumPy and the same CAD kernel for the other [independent study commands](README.md). The three comparisons above reproduced the saved [head](head/results.txt), [load](gates.txt) and [panel](panel/results.txt) records in this review. The helper performs no download. Exact ZIP byte matching can depend on the compression library. The reviewed run used zlib 1.4. Stop if any file or container differs.

The scratch `study` directory restores S41 with its earlier relative references, G41, EE41 and L19. For example, run the archived G41 and EE41 checks from the scratch root.

```sh
(cd study/studies/g41 && python3 -B verify.py)
python3 -B study/hardware/electrical/ee41/verify.py study/hardware/electrical/ee41
```

## What is preserved

[Archive records](sources/archives.csv) identify all five original inputs. [Member records](sources/members.csv) give each file's original order, digest, source revision and disposition. The four discipline manifests are reproduced intact under `sources/`. Of 317 input records, 240 are directly included, 3 already belong to the parent tree, 68 resolve to R44, 1 resolves to R39 and 4 are shared with S41 and G41. The original L19 coordination note is excluded. The [public L19 note](../../hardware/head/h48/l19/REPLAY.md) documents the difference. The shared files are resolved from the original discipline studies. No independent authorization to merge or deploy any model follows from this distribution.

The helper reconstitutes the original S40, S41, G41, EE41 and R45 ZIP bytes. It creates explicitly distinct containers for the 53 L19 engineering records and the two R44 tables used by the panel comparison. In the scratch copies of `packet.py`, `head/audit.py` and `panel/check.py`, only the relevant container names and expected SHA-256 values change. Every used member is checked separately. Equations, geometry, comparison limits and the versioned programs are unchanged.

Skip standalone execution of the original `verify.py` and `packet.py` from R45. Their administrative checks require the old transfer wrappers and a separate copy of the illustrated PDF. The public helper supplies the peer inputs directly. The [R44 receipt](remote.csv) records the reviewed Git object identities. The [S41 illustrated review](../s41/S41-review.pdf) here uses the PDF bytes from the verified S41 archive. No supplier originals or printer machine jobs are included.
