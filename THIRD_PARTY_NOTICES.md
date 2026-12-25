# Scope and third-party notices

Copyright © 2026 Tyson Alcorn. The [MIT License](LICENSE) applies to original SPARK-1 work in this snapshot, including its authored geometry, analysis, scripts, text and illustrations. The public account name tysonalcorn identifies the same author. Product names and trademarks belong to their respective owners. No manufacturer endorsement, certification or grant of rights in third-party materials is implied.

## What is included

- The parked model consists of project-authored solid geometry, including simplified envelopes and interface gauges based on product dimensions. These represent packaging constraints. Consult the manufacturer for production dimensions, tolerances and product terms.
- The paired full views and head detail use the parked S30 model. The four-layer illustration shows an earlier S28 frame. These are original project renders with simplified wheel and connector solids. Color, lighting and iris glow show design intent. DejaVu Sans labels are rasterized. The cross-section illustrates an original joint study and a separate failed support concept.
- The 62 selected 3MF objects are geometry exports from project designs. The mesh register preserves historical process observations. The product profile itself is excluded.
- The Python files contain original design, transfer and numerical verification logic. They do not implement a robot controller.

## Tools used separately

| External project | Role |
|---|---|
| [CadQuery](https://github.com/CadQuery/cadquery) and [Open CASCADE](https://dev.opencascade.org/) | Solid modelling and STEP/BREP translation |
| [NumPy](https://numpy.org/) and [SciPy](https://scipy.org/) | Geometry and engineering checks |
| [Blender](https://www.blender.org/) | Cycles rendering for the paired view and eye illustration |
| [Pillow](https://python-pillow.org/) and [Matplotlib](https://matplotlib.org/) | Rendered engineering graphics |
| [OrcaSlicer](https://github.com/SoftFever/OrcaSlicer) | Historical offline print studies for the [Flashforge Creator 5 Pro](https://www.flashforge.com/) |

These tools and their dependencies retain their own licenses. None of their installers, libraries, font files or printer configurations are included. CAD translator metadata and 3MF object identifiers describe the file format and export process.

## Exclusions

No third-party CAD, manufacturer STEP downloads, manuals, product photography, commercial model-derived renders, external code, firmware, PCB libraries, copied footprints, vendor profiles, bundled fonts, printer commands or runtime binaries are supplied. No supplier agreement or permission is represented. External catalog links in the [engineering notes](docs/evidence.md) serve as citations. Do not repackage a download under the project license.

Only the explicitly indexed snapshot is in scope. Superseded meshes, unrelated design variants, early illustrations, drafts, workshop PDFs, external tooling and historical development records are excluded.
