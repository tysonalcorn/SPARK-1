# S73 planning checkpoint · December 27, 2026

**Research checkpoint, not a release.** The five original UTF-8 tables below are frozen S73 hardware-study artifacts. Source archive SHA-256: `ad694342ea1defefa1119361910a403dd0ddd1956a8c662ad7d2dffdbedfa15a`. A separate review verified the archive identity, selected member bytes, BOM status counts, currency totals, and queue totals. Full cross-discipline R78 review is pending; this checkpoint neither replaces the last reviewed CAD configuration nor implies fabrication, procurement, service or powered-operation approval.

- [BOM](BOM.csv): 225 lots, 136 partial priced/allowance rows, 82 open requirements, seven shared checks. Partial USD 16,501.81–23,465.37 + CNY 9,116 + GBP 15.12 + AUD 7.16. No full landed build estimate, and no duplicated standalone subsystem basket.
- [Cost totals](totals.csv): comparison only; the prior R77/S72 cost is the baseline and S73 changes it by $0.06.
- [Print queue](print-queue.csv): 42 cosmetic parts, 2,856.64 g / 199 h 37 m 48 s, minimum modeled balance 2.91943 mm. Six conditional stock rolls $121.94; actual availability, adhesion, color match and balance are unverified. This does not clear the separately held D04U dome or H12 closure.
- [Orientation comparison](orientation-comparison.csv): 360.28 g and 18 h 36 m 14 s estimated improvement; no geometry changed.
- [Spool comparison](spools.csv): historical comparison scenarios as well as the final queue; do not treat earlier alternatives as selected.

The underlying vehicle remains the S71-B stationary dimensional study with 2,389 reported bodies and the approved 629.7 × 630 × 1,219.2 mm shape. Independent support, battery access, head closure, sensor access, thermal and privacy qualification, safe mobility, authorized multi-floor survey, door/elevator operation and host connection remain unqualified. The original full assemblies, controlled context, PDFs, drawings, binaries, and denied or proprietary artifacts are not published in this checkpoint.

## Selected exact original members

| Archive member | Published file | Bytes | SHA-256 |
|---|---|---:|---|
| `studies/s73/cost/BOM73.csv` | [BOM.csv](BOM.csv) | 37419 | `5a0faf134641926b12d20d38fde6c5aafb0ce921229ef529841c2d96fb392368` |
| `studies/s73/cost/totals.csv` | [totals.csv](totals.csv) | 296 | `08ced63a58562b67b2f98f3f65e74f10f11e71f5c326fbac65fdffe683b14228` |
| `studies/s73/out/queue.csv` | [print-queue.csv](print-queue.csv) | 9070 | `0e90e27ff2f24fa9e61c5a1189595e08cced0f8dbc273b24d426735e444ed63e` |
| `studies/s73/out/change.csv` | [orientation-comparison.csv](orientation-comparison.csv) | 4553 | `e9cbacc3fcc155b9ce829f165dc0aeed52e94a5f7d71f80ac3cf251f6e1e583d` |
| `studies/s73/out/spools.csv` | [spools.csv](spools.csv) | 3139 | `d766c0a50907e308c87a5decef80bb503d09867b5c21c1ac8af9bf166a7cab10` |
