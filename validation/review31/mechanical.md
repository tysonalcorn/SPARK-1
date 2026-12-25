# Independent G32 mechanical review

**Keep all physical work on hold.** This review concerns the 19-body shoulder, tray and wheel study against the parked 2,033-body S30 model. Eleven substitutions and eight additions give 2,041 occurrences and a modeled +42.609 g using the study densities. Access gauges carry no installed mass. The S31 overlay below is a second obstruction check only.

## Shoulder access

Four new M5 stations clear the local Ø5 × 123 mm stem and Ø8.5 × 23 mm head withdrawal. Extending each Ø5 mm axis to the exterior crosses a left skin and **58.90 mm³ of the S30 structural web**. The corresponding S31 web obstructs 124.68 mm³. Skin removal alone does not solve that approach.

A compact rear-entry tool warrants further CAD work. With both upper rear skins absent, 36 rectangular sweep checks cleared all four targets against the modified parked body and the 84 S31 additions. The proposed envelope enters from X −250 at Z817, travels forward to X −35.6 or +10.4, lowers if needed to Z777 and moves 70 mm toward −Y. The three initial sections are a 12 mm square screw envelope at Y −80 to −59, 7 mm stem at −59 to +6 and 32 mm handle at +6 to +76. The last sweep stops checking the screw at the head plane. Verify the actual staged panel removal, holder, captured screw, socket, hand, harness, entry into the bore and reaction torque. Require independent support and a positive catch before any service review.

The assumed 10.277 N·m gravity moment through 5° fall and 1° arrest gives 92.493 N·m factored **average** resistance. At 40 mm leverage the complete row takes 2,312 N. An independent pure torsion case with four equal stations gives 759 N per station. These are demands. Peak arrest, material, seating, preload, thread stripping, fatigue, unequal load sharing and the upstream frame remain open.

Translating the actual screw shapes reproduced all **17** selected interference cases, spanning 0.415–47.210 mm³. Three shoulder and two elbow screws hit the channel, eight wrist screws hit the output and four web screws hit head panels. Review case screws before installing the channel or output plate. Keep the supported root and panel removal sequence under workshop review.

## Tray correction

The corrected [G32 methods](../../studies/g32/methods.md) agree with the geometry and the [tray records](../../studies/g32/results/tray.csv). With the 16.84 mm bore and 16.40 mm sleeve, radial clearance is **0.220 mm**. The 0.20 mm dimension is the improvement over the original. At the outer station, subtract 114 sin(|roll|/2) mm from the radial clearance.

| Roll | Residual clearance | Exact intersection |
|---|---:|---:|
| 0.10° | 0.120516 mm | 0 |
| 0.20° | 0.021033 mm | 0 |
| 0.25° | −0.028709 mm | 2.767 mm³ |

The original Ø16.8 sleeve already collides at 0.021°. The replacement sacrifices 7.29% of section area and 10.51% of elastic bending stiffness, implying 11.74% more deflection under the same isolated linear bending load and supports. Measure bore location, sleeve size, guide roll and deflection together. A 0.20° case leaves only about 21 µm for the remaining combined radial error. Keep independently captured, detached tray staging. The 19 × 84 static interface overlay is clear, yet two tray root gauges hit the S31 post by 188.47 mm³ each and a keeper gauge hits the inner plate by 17.65 mm³.

## Wheel seating

All eight modeled M8 tips reach their blind bottoms. Advancing each just 0.02 mm into its receiver yields 1.0053 mm³ interference. Closing the 0.0625 mm S31 head gap with unchanged geometry would require 3.1416 mm³ of material overlap per screw. Resolve the usable depth, seat thickness, allowable engagement, tolerance limits and washer or screw stack together with a controlled drawing. Do not prescribe a shorter screw from this gauge.

At 0.14 mm inward offset both sizes of carrier screws clear while each split half intersects the pilot by 10.165 mm³. Establish independent pilot registration before clamping. Check assembled runout, bearing load, joint proof and positive wheel retention before any further decision. The split test applies only to the split carrier.

[Replay](mechanical.py) · [Recorded output](mechanical.txt) · [Input digests](inputs.sha256) · [Environment and invocation](README.md)

All calculations and probes are original. Inputs are public project geometry and the proposed project study files. No manufacturer geometry, software, operating approval or physical test is included.
