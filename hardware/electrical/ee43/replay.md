# EE43 offline audit

Original MIT engineering calculations, diagrams and dimensional gauges. The package contains no vendor drawings or binaries. It excludes all procurement decisions. Use Python 3.12.16 and CadQuery 2.7.0 with assertions enabled. In the extracted hardware/electrical/ee43 directory the included snapshot can be checked without external study inputs.

```sh
python -B verify.py results
```

Replace L21_ZIP with SPARK-1-L21-review.zip (SHA-256 de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86). Replace R46_TRADE by the SPARK-1-R46-trade.zip comparison (SHA-256 86865a1c56de8f96034d85bc94e3365fac0d0888d62898b3a07dd224ae390d05). For full regeneration, replace INPUTS by a directory holding the five exact files listed in results/inputs.csv plus SPARK-1-S42-review.zip (SHA-256 83417a844a1e21a5525c969d9f52fba3e39832790b431cb9ebde1483e5ed5305). Keep S30 parts.csv and assembly.zip together. Replace G43_RESULTS by the separate provisional mechanical study results directory with these four SHA-256 identities. Do not substitute subsequent revisions. Input files remain separate review artifacts.

| File | SHA-256 |
|---|---|
| hermes.csv | 160507d784da7f8ffca399757b5281a226a1bd91150155b14bf61d218fba8ae5 |
| energy.csv | dc181585ffe473bf073d3fef09566ea9496be404f573b80828884a7050336b90 |
| locations.csv | 6afacc95c85a0d30696e249a2496fd7d04665647af6d0a7ec946401c76c2a6c3 |
| occupancy.csv | ae8a531a17f2b5110cfcbf16d4e23e76b095c5b76d4f05982c0316c81df42b47 |

```sh
python -B energy.py INPUTS regen
python -B fit.py INPUTS regen
python -B open.py INPUTS regen
python -B g43.py INPUTS G43_RESULTS regen
python -B narrow.py INPUTS regen
python -B validate_peer.py G43_RESULTS regen
python -B carried.py R46_TRADE regen
python -B l21.py L21_ZIP G43_RESULTS regen
python -B verify.py regen
```

Use a new regen directory. Compare regenerated CSVs bytewise. STEP metadata can vary by export time, so verify the solids independently. Each constant-power step solves I × (Voc − Vseries − R × I) = Pout / efficiency + fixed loss using the lower real root. The pack supplies Voc × I. A real root alone does not establish startup, hold-up, interruption or source compatibility. All release flags stay zero.
