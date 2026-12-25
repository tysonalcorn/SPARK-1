# One-channel catch deflection

**Retain the deeper G37 ledge for integration review if the station clears it.** The previous 0.342 mm strip estimate substantially overstates elastic motion of the clamped G36 channel at 3g. The system still has an important alignment limit when contact force rises. Neither channel has a measured rating. No service, manufacturing, purchase or powered release follows.

One side takes the whole 7.1 kg at 3g, or a separate 1,000 N vertical comparison, at X82 Y87. Coordinates in mm describe the left part. The right part mirrors Y. The 1 kN load represents a static sensitivity. Shock magnitude, duration and local yielding remain unknown.

| Tip displacement, mm | G36 at 3g | G37 at 3g | G36 at 1 kN | G37 at 1 kN |
|---|---:|---:|---:|---:|
| Original reduced strip, reference | 0.3418 | — | 1.6361 | — |
| Isolated ledge through X313 | 0.8752 | 0.1137 | 4.1900 | 0.5444 |
| Net section bending alone | 0.0191 | 0.0052 | 0.0914 | 0.0249 |
| Rigid X313 clamp, fine enlarged bores | 0.0530 | 0.0195 | 0.2535 | 0.0933 |
| Full part with ideally bonded sole, 4.5 mm mesh | 0.0568 | 0.0239 | 0.2720 | 0.1146 |
| Combined numerical sensitivity including own gravity | 0.0589 | 0.0250 | 0.2809 | 0.1187 |

G37 adds a **single integral ledge** from X82 to 313, Y80 to 103 and Z210 to 229. Each side adds 100,947 mm³ or 272.56 g at 2.70 g/cm³. The extra vertical end face below Z229 has no bonded restraint at X313. Any contact there with a datum block needs explicit fit and friction review. Check the two mirrored ledges against the receiver and the installation path.

## Alignment at the receiver

The 0.90 mm return bevel minus 0.60 mm adverse starting offset leaves 0.30 mm. At 1 kN the combined estimate leaves **0.0191 mm for G36 and 0.1813 mm for G37** for every other source of relative motion. An extra 0.02 mm alone consumes the G36 margin.

For a virtual joint at X313 Y119 and small rotations, require

```
|vertical error| + 231 |pitch radians| + 32 |roll radians| + all other errors < remaining mm
```

[Original limits](alignment.csv) and [new limits](g37/alignment.csv) report each degree of freedom consuming the **entire** remaining allowance alone. Blank thresholds mean the alignment budget is already exhausted. The figures include absolute moments of the channel weight and the comparison load, without taking credit for any counterweight. The stiffness limits assume uncoupled linear springs at the reference point. For a real base use the joint compliance matrix, including off-diagonal terms and support motion relative to the vehicle. At G37 1 kN and 0.05 mm other error the remaining 0.1313 mm corresponds to **7.8190 kN/mm** in pure translation or **0.5683 mrad** of pitch alone. Shared contributions must fit together.

## What was measured and what was assumed

- [Section script](sections.py) reads the left solid from G36 `results/station.zip`, verifies the archive and original volume, and fuses the rectangular addition for G37 in memory. Sixteen planar BREP sections per case check areas, centroids and second moments against independent rectangular integration. The Ø12 and Ø8 apertures interrupt the 7 and 10 mm web respectively. See [G36 cuts](stations.csv) and [G37 cuts](g37/stations.csv).
- Flexural compliance integrates `(x−82)² / (E Ieff)` with `Ieff = Iy − Iyz² / Iz`. The original strip is 23 × 19.5 over the first 58 mm and 7 × 40 over the rest. It reproduces 0.3417068 mm at the original unrounded 208.8537773 N. A pure ledge excludes the upper channel for the whole 231 mm. The net result assumes compatibility even at split sections and omits shear, warping and local load transfer. Nominal stresses exclude hole-edge and step concentrations. No strength rating comes from that simplification.
- [Elasticity script](elasticity.py) uses original fully integrated eight-node brick elements and isotropic E = 69 GPa, ν = 0.33, a 6061-T6 scenario. A 6 mm line load on the upper corner at X82, Z248.5, Y84…90 replaces the singular point force. The output is its work-equivalent mean displacement. A second line at Y90…96 and superposition give a pure couple and its work-conjugate differential rotation. The compliance at a generalized offset d mm is `a + 2bd + td²`, where a, b, t are the tip, slope and rotational columns. The elastic-axis and roll-coupled terms are `87−b/t` and `b²/t`. This decomposition includes local distortion and twist. It does not identify a universal shear center. At 1 kN the fine enlarged-hole comparisons assign 0.0231 mm and 0.0091 mm respectively to the coupling term.
- The root cases fix the whole X313 section **above and including** Z229. The full-footprint cases extend to X574, include both Ø9 mounting holes and fix every contact node of the sole at Z229 over X313…574 Y88…133. This intentionally stiff boundary allows tension and shear across the pad. It omits uplift, bolt seating, slip and foundation bending. No such bonded attachment is specified. The paired `matched.csv` runs truncate those same meshes at X313.
- Cross holes use cell-center cuts. `enlarged` deletes every cell overlapping the aperture interior. `intact` removes neither cross hole. At 3.5 mm mesh the G36 response changes from 0.2454 to 0.2481 and 0.2493 mm/kN respectively for intact, center and enlarged. A coarser mesh may be artificially stiff. Patch, rigid mode, reciprocal work, support force and moment residuals are checked. Results are converging comparisons, without a guaranteed upper bound.
- [Budget script](budget.py) adds the larger observed matched-grid foot penalty to the 2.5 mm enlarged-hole root compliance, then adds estimated dead sag once. This combines two sensitivities and is not a certified bound on the true response. Contact redistribution, wear, temperature, inertial coupling, foundation rotation, loss of preload, deformation of the other hardware and impact energy all require independent verification.

## Replay

From this folder with Python, NumPy, SciPy and CadQuery 2.7.0, set `G36` to the folder containing the original `station.py` and `results/station.zip`. Set `OUT` to a new results directory. Keep assertions enabled. The original outputs sit at its top level and the revision in `g37/`.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for variant in original cap
do
    python -B sections.py "$G36" "$OUT" "$variant"
    python -B elasticity.py "$G36" "$OUT" "$variant"
    python -B elasticity.py "$G36" "$OUT" "$variant" matched
    python -B elasticity.py "$G36" "$OUT" "$variant" sole
    python -B budget.py "$OUT" "$variant"
done
```
