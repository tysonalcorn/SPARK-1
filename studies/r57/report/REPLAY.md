# Repeat the comparisons offline

Use Python 3.11+ with assertions enabled in this directory. The first seven calculations use the standard library. The paired .txt logs record the original numeric outputs. Do not connect equipment.

```sh
python3 -B allow.py
python3 -B grip.py
python3 -B travel.py
python3 -B trade.py
python3 -B rail54.py
python3 -B s52.py
python3 -B yaw32.py
python3 -B roll.py "$R54" "$R56"
```

For the last line, R54 and R56 must point to the root directories of the public [R54 snapshot](https://github.com/tysonalcorn/SPARK-1/tree/4b02e803ec2178a04341e9c0f35abdc59ffcb367) and [R56 snapshot](https://github.com/tysonalcorn/SPARK-1/tree/1ba3e0b6109b1fb7f88afa7dcb583b678ea124a0). Their prior support records are referenced once. L32 reused parts31, spin31 and mass31 byte for byte, so they live under L31 here. Earlier references named inside the original tables may be outside this data selection.

The S52-Q and G54 copies of quad.zip both hash to `33c9709d4ad647fdb75325114714c70881471e5a1c75f76d6c47c9afb033459f`. The common whole-axle cases reproduced by grip.py give 30/30 front and 18/30 rear. S52's broader pose set and G54's individual corner approaches explain the different denominators. The calculations impose prescribed contact assumptions and do not solve a new equilibrium if a roller touches the floor. Grip bounds on disturbed contacts remain conditional.

### Optional original geometry cross-check

The study source manifest gives the exact original S52 and L32 archive names and SHA-256 digests. From those complete originals only, supply S52DIR pointing to extracted studies/s52 and L32DIR pointing to the extracted head directory. With CadQuery 2.7, run the following. The selected text tree intentionally omits the full inputs. The two scripts report interference and preserve every input unchanged.

```sh
python3 -B overlay.py "$R54" "$S52DIR" "$L32DIR"
python3 -B deck.py "$S52DIR"
```

The [prior supplement](../supplement/READOUT.md) requires the full G53 and L31 originals for its optional offline replays. All archive names and dispositions are in [sources.csv](../sources.csv) and [scope.csv](../scope.csv). The report is an evidence record only. No protected input, supplier manual, nested archive or scene asset is distributed. It contains no physical validation.

