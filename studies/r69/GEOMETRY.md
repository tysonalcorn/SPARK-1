# Rejected CAD examples · inspection only

**No fabrication, assembly, power, purchase or motion.** These small diagnostic assemblies do not form an installed robot. The main assembly, parts list and all release holds stand unchanged.

| Original geometry | What to inspect |
|---|---|
| [Door in plan](S64/studies/s64/exchange/swing90.step) | Palm enters the lever even though both jaws miss. |
| [Grasp in isolation](S64/studies/s64/exchange/grip25.step) | Both jaw overlaps with a depressed Ø25 mm lever. |
| [Two-ring support](L46/studies/l46/cage46.step) | 113 modeled support solids and [names in order](L46/studies/l46/cage46.txt). The damaged-rail clearance fails. |
| [Rotary comparison](L46/studies/l46/direct46.step) | 42 additional solids and [names in order](L46/studies/l46/direct46.txt). A sustained fault defeats the modeled brake. |

[Original construction](L46/studies/l46/study46.py) and [input attribution](L46/studies/l46/origin46.csv) permit the offline [replay](report/REPLAY.md). The scripts require only the loose project inputs for the 155-solid head regeneration. No images, nested archives, supplier assets, print files or host snapshot are included. Component IDs and historical prices do not confer permission to build.
