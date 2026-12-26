# Command audit

R48 independent digital validation. Public SPARK-1 research evidence. No executable machine instructions, vendor CAD, manuals, input archives, reference images, credentials or private links are embedded. The original research scripts, result tables and notes in this review are intended for the project's MIT licensing. Supplier links identify sources, without relicensing third-party material. No repository writes.

## Inputs and procedure

Use the exact preserved source ZIPs and manifests listed in inputs.csv. Place verified copies under inputs/ using the replay names in that table. The G44 frozen ZIP is given a local review alias with identical bytes. Four engineering ZIPs plus the EE45 follow-up are separate inputs. S44, L22 and G44 were additionally checked against their external member manifests. Main and the research branch were read via the GitHub connector. The commands below are replay commands for the successful, retained results.

Runtime used Python 3.12.16, CadQuery 2.7.0, NumPy 2.3.5, and CadQuery's OCP dependency. No network or device interface is required by the independent checks. Run from an extracted review folder. Compare results with reasonable floating-point tolerances. Several scripts overwrite their own output tables, so run in a copy. SHA256SUMS verifies the distributed files before rerunning.

```sh
sha256sum -c SHA256SUMS
python3 -B verify.py > verify.txt
python3 -B paired.py > paired.txt
python3 -B body.py > body.txt
python3 -B facade.py > facade.txt
python3 -B shell.py > shell.txt
python3 -B service/check.py > service/results.txt
python3 -B neck/check.py > neck/results.txt
python3 -B power/check.py > power/results.txt
python3 -B bay.py > bay.txt
python3 -B low/audit.py > low/results.txt
python3 -B elbow/replay.py > elbow/results.txt
python3 -B hand/check.py > hand/results.txt
python3 -B rolling.py > rolling.txt
python3 -B matrix.py > matrix.txt
python3 -B sill.py > sill.txt
python3 -B outings.py > outings.txt
python3 -B ee45/check.py > ee45/results.txt
python3 -B sleeve/audit.py > sleeve/results.txt
```

## Remote comparison

The verified public manifest is expected.csv, the R47 staging tree.csv with digest 5173c50cb9ac272f35a3942c122a00c92eb4da2c51782d13473a8f47d9a27e2c. The captured remote.csv and branch.json contain sanitized fields from these read-only checks.

- [main](https://api.github.com/repos/tysonalcorn/SPARK-1/git/ref/heads/main) and [research branch](https://api.github.com/repos/tysonalcorn/SPARK-1/git/ref/heads/research/r47-reviewed-studies)
- [commit and parent](https://api.github.com/repos/tysonalcorn/SPARK-1/git/commits/9107141694fb33ba82164342ea744df6e87f0ebb)
- [recursive non-truncated tree](https://api.github.com/repos/tysonalcorn/SPARK-1/git/trees/6a38624f19e8976c629c27cf4fe00fef2ceb61dc?recursive=1)

verify.py checks all 608 path, mode, size and Git blob identities, recomputes 40 subtree IDs and the root, and checks the single parent against captured main. This is object-level verification. GitHub's REST compare cap is immaterial. The review did not redownload all 608 file bodies. Branch tips may move after this observation.

## Scope and limits

- Independently read CAD exports, selected solid pairs, triangle adjacency and reported deposition bounds. No production software, reslicing, machine run, actual vendor parts or physical load tests. Survey scope and poses are model cases. No recording, workstation operation, user data transfer or autonomous action.
- Source inputs use SHA-256, member checksums, named configurations and retained numerical output. The independent scripts do not execute upstream candidate code. CadQuery reads solid envelopes, including abstract reservations. Numerical results are not toleranced engineering drawings.
- Reviewed visual files inside L22, S44 and G44 are individually hashed in the member lists. Earlier private comparison images were viewed locally and excluded. Earlier paired S09 SHA-256 440187bc88a0b8a4af531239cd8d8f3e8358dbd2b6c80c1734b2f74938c269b3, S04 7694e8301af0a69bd5821a2b45d6d4eaa10bf904f8233e3566ebff54dc69503b, Utility Arms d6fb42b2d1956414b02a1a84666469731b396c3a856948c3169b668d67142a47.
- See source citations in DRIVE.md and each subsystem note. The MTA English sheet was inaccessible directly. The corresponding German V45 catalog was available from the manufacturer's family page. Earlier charging sheet access and catalog conflicts are identified in power/notes.md. No supplier agreement or price validation follows from these citations.
