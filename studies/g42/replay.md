# Reproduce the digital study

Use Python 3.12, NumPy 2.3.5 and CadQuery 2.7.0. The diagram script needs Matplotlib. Keep assertions enabled.

```sh
python -B verify.py
python -B verify.py --cad
```

The first check uses the standard library only. The second also reads the [ordered geometric gauge](results/Envelope.zip) as STEP and BREP. Both contain nine valid, matching solids. The largest default STEP volume difference from the model table was 0.0761 mm³ on a 74,548 mm³ post. That exceeded an initial 0.020 comparison. The check now also computes both formats with adaptive OpenCascade volume integration at 1e−9 precision and requires the paired difference below 0.020 mm³. Default STEP and BREP comparison thresholds to table are 0.1 and 0.0001 mm³, and the bounding limit is 0.002 mm. Exchange checks are independent of fit tolerances.

For full regeneration work on a fresh copy. Set S42 to the absolute directory containing the peer studies/s42/results files. The nine exact file hashes are checked in envelope.py and phase.py, and listed in inputs.csv. No vendor CAD is necessary. Commands write inside this study only.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B mobility.py
python -B bounds.py
python -B envelope.py "$S42"
python -B adapter.py "$S42"
python -B shop.py "$S42"
python -B phase.py "$S42"
python -B plots.py
python -B verify.py --cad
```

The release field is zero throughout. Counts are records, including aggregates, reused nominal geometry and negative controls. They do not represent independent machines or probabilities. CSV labels preserve old station IDs after hypothetical relocation, so interpret them with the offset table. The S42 front and back poses share the core and must never be stacked or purchased twice. Distances in geometry scripts are mm, motion scripts use SI unless annotated. Contact checks first exclude face contact and nonoverlapping bounds. Positive Boolean volume above 0.00001 mm³ counts as interference. This is discrete screening, with no proof of continuous travel or tolerance closure.

The deck is an enclosing rectangular reservation, so a hit identifies a packaging conflict to resolve, not an exact supplier surface. The upper group is incomplete. Moving the middle ring with the panels preserves their internal pose. Only changed pairings are retested. The first post-trim experiment retains the holes in place as a negative control. The adapter model moves the hole pattern from the outset. Reproduce the 45 mm gauge by keeping the Z855 group, shifting the remaining middle group, removing the Z218 set and replacing four post solids by the four new IDs. The adapter has no OEM anchorage. No supplier mounting holes are claimed.

Keep the supplied archive intact. STEP timestamps and numeric representation may vary on regeneration. Use the external manifest for exact distribution identity, then compare data rows, geometric fits and exchange checks independently.
