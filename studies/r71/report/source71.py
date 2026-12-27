# SPDX-License-Identifier: MIT
"""Recreate local analytic parts in memory. No upstream chassis input or output files."""
from pathlib import Path
import cadquery as cq
import sys
g,s=map(Path,sys.argv[1:])
sys.path[:0]=[str(g.resolve()),str(s.resolve())]
import wheel,compact
def match(named,src):
    parts=cq.importers.importStep(str(src)).val().Solids()
    for k,t in named.items():
        assert t.isValid()
        o=next(r for r in parts if (r.Center()-t.Center()).Length<1e-5 and abs(r.Volume()-t.Volume())<1e-5)
        parts.remove(o)
    assert not parts
    print(src.name,len(named),'reconstructed centroids and volumes matched')
match(wheel.base()[0],g/'results/station.step')
match(compact.model(),s/'exchange/compact_lever.step')
