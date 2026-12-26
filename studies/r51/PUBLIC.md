# Exact archive restoration

Start with the [research status and corrections](../README.md). This branch adds original design and review work to [the public baseline](https://github.com/tysonalcorn/SPARK-1/tree/111f0800b9665d278829ec153df25a1536158e7b). It makes no installation or build selection. The 740 archive members reduce to 692 unique original byte sequences. The manifest references 39 at prior public commits. The remaining 653 are stored here once. Compressed CAD and split large assets are lossless.

## Prepare offline copies

Use clean checkouts with original line endings. The two prior directories must contain [R48](https://github.com/tysonalcorn/SPARK-1/tree/c4f210eb489f3f927f8636acbfae4317d58f45b8) at `c4f210eb489f3f927f8636acbfae4317d58f45b8` and [R49](https://github.com/tysonalcorn/SPARK-1/tree/b6f1fa3e300e79b9a3f19c06bbf9c33b2cc1508b) at `b6f1fa3e300e79b9a3f19c06bbf9c33b2cc1508b`. Do not merge them. From this branch's root, with those trees beside it, run the following offline.

```sh
python3 -B studies/r51/restore.py ../R48 ../R49 ../restored
```

Use a new output directory. The standard-library script validates the three manifests, every stored part, all member digests and eight reconstructed ZIPs before writing. No CAD programs or model code run. Exact ZIP reproduction was checked with CPython 3.12 and zlib 1.4. Different compressors can generate different streams. If a container checksum fails on another runtime, use the optional final argument `--members-only` with a new output directory to validate and recover all member bytes without regenerating ZIPs.

- [archives.csv](archives.csv) pins the container identities and ZIP metadata.
- [members.csv](members.csv) maps each study, original filename and ordinal to a logical path and reference.
- [storage.csv](storage.csv) maps each unique logical asset to the ordered download paths, sizes, hashes and encoding. For manual recovery, concatenate parts in numerical order, then unpack the single-member wrapper only for encoding `zip`. Encoding `raw` leaves original bytes intact, including original nested ZIPs. CSV paths are relative to each referenced checkout.
- The output holds folders S46, G46, EE47, L25, R50, G47, EE48 and R51, plus input for the exact ZIPs. Keep the archives immutable and run only numerical or CAD inspections in a copy.

## Scope of replay

See [R50](../r50/REPLAY.md) and [R51](review/REPLAY.md). Use the restored R50 and R51 folders in place of the corresponding report directory. The review files reflect their frozen historical context. L25’s original review wording predates this research snapshot. Branch inventories and validation tables describe digital results only.

R51 replay uses only the G47 and EE48 extractions and the two source ZIPs. To reproduce EE48's original context separately, copy these public G47 results into a fresh flat folder by filename. Use authority.csv, cart_mass.csv, crawl.csv, guide_delta.csv, ledger.csv, loaded_D.brep, loaded_D.csv, mass.csv, pod_kg.csv, port_delta.csv, pull_delta.csv, service_stack.csv, vehicle.brep, vehicle.csv and width.csv. Add stages.csv and upper.csv from the EE47 tables folder. The 17 required file contents match individually. No separate replay package is distributed.

R50 retains the original manifest for provenance. Its two-entry predecessor body companion is excluded. Consequently the original five-input checker, the predecessor comparison in panels.py and full upstream EE47 regeneration need additional inputs. This branch's restoration verifies all four R50 source archives independently. The public package does not supply outside slicer profiles, supplier files, personal reference images or hardware. Use frozen result tables wherever an upstream regeneration dependency is absent. No predicted print, load result, price or charge time replaces physical qualification.

