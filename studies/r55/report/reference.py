"""Lookup unchanged R54 inputs by exact SHA-256 in the public reference checkout."""
from pathlib import Path
from hashlib import sha256
import sys
prior={'G51/studies/g51/basis/controller_mass.csv': ('studies/r54/G50/studies/g50/results/controller_mass.csv', 'b64e3ce6d94ced1df34526ec7bc1d15949217cd2bcbfc18b97ca8b9ce03eb185'), 'G51/studies/g51/basis/moments.csv': ('studies/r54/G50/studies/g50/results/moments.csv', '7be78aa2a06e571d6e84e94bc3599dc46298dca9c0ec0ef1aaff127f76fec2ff'), 'G51/studies/g51/basis/passive_mass.csv': ('studies/r54/G50/studies/g50/results/passive_mass.csv', '22efb83520f82111ea1141cb3924f04d16da408de4f6d9fcdf7906c589aeb9c9'), 'L29/fixed-weight.csv': ('studies/r54/L28/fixed-weight.csv', '0a4875c9ff9b248afdd816120839133ba3f0a608311f28c9e4a46bec63eb35da')}
def resolve(p):
 if p.exists():return p
 n,h=prior[p.relative_to('..').as_posix()]
 q=Path(sys.argv[1])/n
 assert sha256(q.read_bytes()).hexdigest()==h,n
 return q
