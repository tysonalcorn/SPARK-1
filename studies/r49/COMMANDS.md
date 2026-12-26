# Reproduction and boundaries

R49 is an independent digital study. The original analysis code and reports are intended for the SPARK-1 MIT project. No uploaded design archives, vendor documents, customer files, credential material, application or robot control code are included here.

Validate the evidence first using `sha256sum -c SHA256SUMS` from the extracted directory. Copy the frozen 12 files named and hashed in [inputs.csv](inputs.csv) into a separate `inputs/` beside the scripts. Keep these source inputs separate from the evidence. Each study archive member is recorded in [members.csv](members.csv). The five packages have 448 entries. The EE46A 32 CSVs include 12 snapshots in addition to 20 result tables. All 4,845 result records were counted. Only the indicated calculations were independently reproduced.

Tested with Linux, Python 3.12.16, CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1 and NumPy 2.3.5. Use a scratch copy because some checks recreate CSVs. Do not disable assertions. These commands read data only from the frozen archives, with no supplier or robot connection. Numerical tails may vary by kernel version or iteration order. No physical samples, dynamics, powered tests or slicer jobs ran in this independent review.

```bash
set -e
python3 -B branch.py
python3 -B inventory.py
python3 -B skin.py
python3 -B sequence.py
python3 -B lift.py
python3 -B compare.py
python3 -B mass.py
python3 -B arm/check.py
python3 -B wheel/wheel.py
python3 -B contact.py
python3 -B transfer.py
python3 -B power/recheck.py
python3 -B power/supplement.py
python3 -B supplement.py
python3 -B architecture.py
```

The accompanying text outputs preserve measured digital comparisons. The geometry checks use nominal positive volume, sampled paths and the explicit omission sets. Tangency, a zero intersection or an omitted obstacle cannot establish assembly, stopping or compliance. The bearing, traction and current screens use inherited scenario parameters and independent calculations. Real motor ratings, response and tolerance stacks remain open. Inspect each gate separately.

## Source identity

* The [public R48 commit](https://github.com/tysonalcorn/SPARK-1/tree/c4f210eb489f3f927f8636acbfae4317d58f45b8) was read via the GitHub connector. The captured refs, sole parent, commit and full recursive tree records are in branch.json and remote.csv. expected.csv is the previously verified content inventory. branch.py compares paths, modes, IDs and sizes for all 539 entries, re-encodes all 39 directory objects and computes the root. This establishes complete identity at the read, without asserting a fresh download of every blob. No branch edits.
* The frozen EE46A snapshot/centres.csv SHA-256 is 2d64685902ac8296fbcb82b3a58c3d3d01771cc8d40466cbf43ea7a9df4bf959. The subsequent **working** L24 centers digest fe2f77e16da78422ba1cf6bc9ea47859e656e7324b860e6ef5c2def12807dbb6 differs only in the rotor row. The sensitivity in supplement.py pins the later datum explicitly. The corresponding working orders.csv digest 8b2bdabc7eb8507ee30b1f4f61a9f7117ebc9ec853cb9a36e2df40be577bfa3f already lists one brake kit and describes the extra hub as mass uncertainty. Preserve that distinction. These are source comparisons outside the frozen five, not a review of a final L24 package.
* Public supplier links and page references are in POWER.md, arm/findings.md and power/FINDINGS.md. Checked catalog PDFs were excluded. SHA-256 of Kendrion 4061b3de62db96d27644fda3f1c36c05f835b48f0730e4ebddbac9b17ef64d79 and MTA 8bbf7b1ec982ed571b3ad8391a047b2b46b34d310103bd5b391474ad05be4780. Drawing and application limits still need confirmation. The aesthetic comparison is qualitative and makes no certification or acceptance decision.
