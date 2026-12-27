# Seven failed-study CAD examples

These are original project STEP diagnostics in millimetres. View them independently. Coordinates belong to the indicated local frame. They do not form an installed robot, fabrication drawings or certified part models. No supplier CAD is included.

| Model | Solids | What to inspect |
|---|---:|---|
| [Lever insert](S65/studies/s65/exchange/lever.step) | 30 | Articulated yaw carrier, roll joint and two liners |
| [Bar pad](S65/studies/s65/exchange/bar.step) | 21 | Alternative insert on the same carrier |
| [Inclined capture](S65/studies/s65/exchange/capture.step) | 31 | Lever gauge at 60° yaw, 30° roll, nominal centered clearance only |
| [Released position](S65/studies/s65/exchange/release.step) | 31 | Opened insert at 60° yaw and zero roll. The returning leaf is absent. |
| [Brake and rail](G69/studies/g69/results/conflict.step) | 2 | Right-front holding brake intersects the frame rail. Positive volume is intentional. |
| [Head support](L47/studies/l47/support47.step) | 74 | Bearing, spindle and backup path at the body datum |
| [Yaw drive](L47/studies/l47/drive47.step) | 24 | Brake, belt and a replacement deck. The brake is a simplified envelope. |

## Independent readback

From this directory, in an environment with CadQuery 2.7.0, run

```sh
python3 -B report/view70.py
python3 -B report/witness70.py S65/studies/s65
python3 -B report/gauge70.py
```

[view70.py](report/view70.py) uses the included [S65 primitives](S65/studies/s65/core.py) and [insert construction](S65/studies/s65/tool.py) to rebuild the four tool views in memory. It matches all 113 solids one-to-one by bounds, volume and solid intersection, then checks the reconstructed brake and rail overlap. These counts repeat the shared parts across poses. [witness70.py](report/witness70.py) probes the centered handle and roll-lock access. [gauge70.py](report/gauge70.py) matches the 98 head solids to occurrence bounds and perturbs only the spindle. These calculations use no external CAD or network. Floating-point results near tangency depend on the geometry kernel.

No whole-chassis CAD, supplier files, machine instructions or print meshes are offered in this selection. The panel files were compared digitally with their 26 hash and closed-edge records. No panel was printed. See [replay scope](report/REPLAY.md) for what can be checked without the original vehicle.
