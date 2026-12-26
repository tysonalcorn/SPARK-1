# R45 independent verification

Read [the handoff](HANDOFF.md) first. This ZIP contains original audit code and findings only. No active hardware, CAD for manufacture, machine jobs or copied vendor material is included.

## Reproducibility

Use the saved inputs matching [inputs.csv](inputs.csv) in a local `inputs/` folder beside these scripts. Keep the filenames unchanged. Use Python 3.12, CadQuery 2.7, NumPy and PyMuPDF. Run without Python optimization because checks use assertions. Work in a disposable copy, offline. Packet checks populate three exact files under inputs/peers from the validated L19 packet. No external engineering repositories are needed.

```sh
python3 -B verify.py
python3 -B packet.py
python3 -B joint/check.py
python3 -B bed/audit.py
python3 -B panel/check.py
python3 -B peers.py
python3 -B support.py
python3 -B gcheck.py
python3 -B gates.py
python3 -B head/audit.py
python3 -B hcheck.py
python3 -B service/check.py
python3 -B electrical/check.py
python3 -B packfit.py
```

The remote receipt records the GitHub blob ID returned for each path at the pinned R44 commit using the contents lookup restricted to the first line. GitHub reports the full file object identity even when content was truncated. The checks compare those results with the reviewed tree.csv and independently reconstruct the Git tree. The checker reads this captured receipt and does not call GitHub.

## What was compared

* [S41 support](support.csv) uses exact BREP masses with S39 density assumptions, vertical point reactions at the surviving three corners and a worst-direction 100 N force at Z865. Bench and post planes exclude components below each modeled interface. Row loss takes the adverse unsupported moment about a remaining line. It is a bound without substrate or lateral credit.
* [Peer pair volumes](cross.csv) use BREP overlap over 0.00001 mm³ after positive bounding-box screening. [Access](access.csv) compares unobstructed tools and [plate substitution](host.csv) records the actual conflicts. The proposed transfer of port centers into the G41 body is only an in-memory Boolean. The Ø12 holes remain hypothetical. [Lower-stop alignment](lower-fit.csv) rotates the plate around its origin and compares actual stops with axial bolt clearance.
* [G41](G41-replay.csv) includes swept boxes for large parts, sampled fasteners, drivers and local feet with nominal and deliberately blocked controls. Bar placement, side-foot foundation, omitted external support, human access and emergency capture are unproven. [Load checks](gates.txt) give model demands. The whole-X-row result assumes the entire peak horizontal force acts normal to the remaining row. No parallel path is credited.
* [Head](head/results.txt) treats W and C independently. [C access](head/brep.txt) checks the early drivers against local structures, the late drivers against the crown, and selected X translations of the lower shoes. The offset shoe comparison does not move or qualify an assembled head.
* [Connector](service/results.txt) is a geometric gauge only. [Electrical](electrical/results.md) recalculates selected power, contact and braking results. [Pack fit](pack-witnesses.csv) reports reimported full-volume intersections with the largest archived obstacle in each failed envelope. The other pair counts are reconciled to their recorded tables. The nominal N40 box uses the same bounds as the existing proxy and does not establish handling space.
* [Panels](panel/results.txt) compare unchanged digital slice outputs and actual CAD withdrawal overlays. No mesh was re-sliced or manufactured here. [Bed](bed/results.txt) and [joint](joint/results.md) include new adverse cases. A geometrical pass, controlled failure or catalog maximum cannot establish safety or release an operation.

Minor kernel and floating point changes can affect near-tangent volumes. The exact archive hashes control this review. All subsystem costs are conditional. No row was added to vehicle procurement.
