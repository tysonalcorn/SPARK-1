# Reproduce the R51 digital review

Use a fresh directory with the unmodified archives under input and their contents extracted under G47 and EE48 respectively. Use this review directory as a sibling named R51. inputs.csv lists the two SHA-256 archive identities, 155 members, sizes and member hashes. No separate replay attachment is required for this independent work.

Use Python 3.12, CadQuery 2.7.0 and SciPy. Run these in R51 with assertions enabled. The matching text files are reference outputs. The BREP imports and exact-solid intersections may take several minutes.

```sh
python3 -B validate.py
python3 -B fit.py
python3 -B service.py
python3 -B arm.py
python3 -B drive.py
python3 -B power.py
```

The CAD replay checks ID order and dimensions against the G47 native BREP. It imports independent EE48 STEP views, checks matching dimensions and volumes, applies declared substitutions and repeats discrete rigid service comparisons. It uses conservative per-item axis-aligned projections for the passage sensitivity. The narrow CAD package and source ratings are contextual comparisons. No dynamic simulation, harness deformation, print strength, field data, real charge schedule or component safety validation follows from these calculations.

Original SPARK-1 work under the project MIT terms. Supplier links in power.md are citations. No manufacturer assets or personal materials included.

