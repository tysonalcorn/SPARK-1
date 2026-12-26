# Reproduce the R52 checks

Use Python 3.11 or 3.12 with CadQuery 2.7, NumPy and SciPy. Start with a fresh directory containing report (extract this review there), input (the four frozen ZIPs in inputs.csv) and separate G48, EE49, S47 and L26 directories holding those extractions with all member names unchanged. Do not merge full assemblies. Only the host and handle scripts require one additional public logical file. Extract [the archived EE48 gauge](https://github.com/tysonalcorn/SPARK-1/blob/9e360bd69fd934ac3db8ad5fab34631f86e415ec/hardware/electrical/ee48/EE48-exit.step.zip) to EE48/hardware/electrical/ee48/EE48-exit.step as a sibling of the other study directories. Its SHA-256 is checked in validate.py. No private replay bundle, physical equipment, camera feed or motion code is used.

From report run these commands in order. Compare with the included text results. Minor geometric kernel differences near tangencies are possible. coupled.py reads the supplied base.txt first-contact results. To challenge those inputs, redirect a fresh base.py run to a temporary file and compare the two before repeating coupled.py. join.py is the longest solid check.

```sh
sha256sum -c SHA256SUMS
python3 -B validate.py
python3 -B branch.py
python3 -B base.py
python3 -B pilot.py
python3 -B energy.py
python3 -B neck.py
python3 -B stop.py
python3 -B host.py
python3 -B handle.py
python3 -B join.py
python3 -B coupled.py
python3 -B printcheck.py
```

To repeat only the offline shield slicer study, pass the local profile directory as the first argument to printcheck.py. It must contain profile-0.json through profile-14.json matching S47 studies/s47/print/profiles.csv and the extracted [OrcaSlicer v2.5.4](https://github.com/OrcaSlicer/OrcaSlicer/releases/tag/v2.5.4) Linux AppImage at squashfs-root. The script checks binary and source hashes before any slicing. Temporary motion files are discarded. No slicer, profile, vendor drawing, private asset or device output is distributed here.

The read-only remote check used the GitHub Git data endpoints under tysonalcorn/SPARK-1 for the main and research/r51-reviewed-studies head refs, the commit and its complete recursive tree. branch.json and remote.csv retain only public IDs and sizes. expected.csv is the independently prepared R51C tree manifest. branch.py checks every mode, ID, path and byte count and rebuilds the directory IDs. The comparison uses Git object identities, without claiming a second network download of every blob.

This report contains original analysis under the project's MIT terms. Factual supplier links identify the source material and its limits. Source measurements, real safety functions, actual qualifications and release approval are absent.
