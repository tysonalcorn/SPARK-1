<!-- SPDX-License-Identifier: MIT -->
# R68 · Two different S63-P bays

Run `python3 -B report/bay68.py .` from the R68 study directory. EE68's `basis/P_Pindex.csv` places the inner faces at ±73.7 mm. Frozen S63 `out/Pindex.csv` puts them at ±86.2 mm, matching the G66B gap. The 166 mm pan thus goes from **9.3 mm overlap to 3.2 mm clearance per side**.

EE68 `Pservice.csv` records eight earlier clashes, one keeper, collar, joint and screw per rear housing. At 250 mm travel the pan and one strap hit both housings. The eight raised hardware pairs reproduce using `travel0.csv` bounding boxes. None of those pairs overlap on the final S63 housing bounds. G66B's `service.csv` reports no corresponding clashes. A matching gap alone cannot validate the complete final assembly.

The **3.651 mm** minimum in `egress_sweep.csv` measures the expanded cassette envelope against 16 cable and plug shapes at 0.5° and 2 mm offset. The housing test at 0.5° uses only 1 mm offset. The same conservative angular envelope leaves 0.434 mm to the housing plane at 1 mm, but overruns it by 0.566 mm at 2 mm. This is a failed clearance bound, not proof of solid contact. Require matched geometry, guided alignment, strain relief and independent support before service. No physical validation.
