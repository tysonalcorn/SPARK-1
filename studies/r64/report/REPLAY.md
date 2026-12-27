# Reproduction boundaries

From this study root, use Python 3.10+ with assertions enabled.

```sh
python3 -B report/check.py
```

This checks selected input sizes and SHA-256 digests in [scope.csv](../scope.csv), then runs nine independent standard-library checks and compares their output line by line. There is no hardware communication. The paired head challenge uses the seven relevant fields of the identified R63 row if the duplicate CSV is absent.

| Program | Scope |
|---|---|
| brace64 | L41 stationary support budgets, geometry tolerance, extraction counts, peak ratios, angular integration and brake power. Uses supplied beam extrema. |
| support64 | G61 contact projection, shift limits and passive contact bounds. Counts of supplied force results are checked separately from terrain. |
| yaw64 | Two adverse support azimuths, brake torque, source, stock, modeled engagement and service. |
| corner64 | Four matched station quantities, whole stock, load path and comparable pricing subsets. |
| kin64 | S59 square-edge rigid geometry, right-side braking inequalities, tool and price records. A negative rear force means the load allocation is impossible. |
| ee64 | Energy and voltage consistency, 3,168 duty intervals, 720 cases and the share limit. Temperature and load inputs remain assumptions. |
| bus64 | Schedule replay using supplied leg demands and durations, source roots, power floor correction. No claim of a route optimum. |
| offset64 | Paired independent controller and converter positions by rectangle separating axes. |
| match64 | Cross-checked masses, pricing scenarios, K400 force and power boundaries, support reactions, print and assembly tallies. Ideal actuation counts come from the supplied solver. |

Optional reproductions below need original project archives. Public tables do not contain native assemblies. Full-source checks preserve unfavorable cases. No omitted asset is required for the nine portable checks.

* [CAD log](cad64.txt) from [cad64.py](cad64.py), CadQuery 2.7.0, arguments G61 results directory, L40 root, S59 out directory. Verifies the 23-piece corner STEP, compares the two native assemblies, tests opposing motor retraction, lower tools, straps and candidate reservations. Only those assemblies and probes are tested.
* [Neck log](neck64.txt) from [neck64.py](neck64.py), L40 root. Checks validity of 2,422 native bodies and repeats 122 local sweeps against the scene as static intersections. It does not certify arbitrary motion. Positive volume threshold 0.0001 mm³.
* [Electrical placement log](plate64.txt) from [plate64.py](plate64.py), arguments G61 results, EE62 electrical root and EE63 electrical root. The prior original EE62 primary exchange is pinned by SHA-256 using the EE63 manifest. Compare the same independent controller offsets and a single common rigid transform. Boxes only.
* [Source log](origin64.txt) from [origin64.py](origin64.py), starting from a local working directory with the four original studies unpacked below their study labels. Its argument is the preceding study directory containing the matching S58, EE62 and L39 originals. Checks panel hashes and the 25 EE63 source links against the actual studies. External reproduction contexts excluded.

All QA statements have a digital scope. No fabrication tolerance, working load, site survey, runtime, camera behavior or powered stop was measured.

