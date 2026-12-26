# Recover the exact studies

Use four clean checkouts from this public project and a fresh output path outside them. The R52 checkout supplies this directory. The three additional inputs are the exact public [R48](https://github.com/tysonalcorn/SPARK-1/tree/c4f210eb489f3f927f8636acbfae4317d58f45b8), [R49](https://github.com/tysonalcorn/SPARK-1/tree/b6f1fa3e300e79b9a3f19c06bbf9c33b2cc1508b) and [R51](https://github.com/tysonalcorn/SPARK-1/tree/9e360bd69fd934ac3db8ad5fab34631f86e415ec) commits. Preserve original line endings. Each is a separate checkout. From the R52 repository root run the following with Python 3.11 or newer.

```sh
python3 -B studies/r52/restore.py ../R48 ../R49 ../R51 ../recovered
```

[restore.py](restore.py) uses the standard library and reads only local data. It verifies [storage.csv](storage.csv) against stored bytes, expands ordered chunks and individual compressed CAD files, verifies the original names and digests in [members.csv](members.csv), and rebuilds the five frozen ZIPs in [archives.csv](archives.csv). Different compression-library versions can produce different compressed bytes. If only container verification fails, pass a new output directory and append `--members-only` to verify every member without claiming identical ZIPs.

Read the restored S47, G48, EE49, L26 and R52 folders separately. For independent checks, R52 is the report directory and requires the earlier EE48 STEP gauge as described in [the replay guide](review/REPLAY.md). No EE49 separate replay context, licensed slicer binaries or supplier documentation are included. The original study generators can have additional prerequisites. Do not execute device workflows or use study files as manufacturing instructions.

The component files and their original relative links are authoritative after restoration. A numbered part of a stored file is not itself an exchange, model, illustration or standalone ZIP. Historical studies and parent files are identified by immutable content rather than rewritten paths.
