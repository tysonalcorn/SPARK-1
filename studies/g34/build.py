"""Recreate detached geometry and decision tables only, no device I/O."""
from pathlib import Path
import sys
from model import load
from controls import controls
from exchange import write_views
import stow
import reactions
import manual
import corridor
import grab
import plate
import partial
import strip


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    # A passing digital replay must reproduce the rejection, not enable movement.
    points=reactions.run(out)
    assert len(points)==576 and all(r["disposition"]=="HOLD" for r in points)
    strip.run(out)
    p=load()
    omitted=stow.run(p,out)
    assert len(omitted)==46
    d=corridor.run(out)
    d.update(manual.manual(p,out))
    write_views(out,"doors",d)
    write_views(out,"grip",grab.run(p,out))
    plate.draw(out)
    write_views(out,"controls",controls(p,out))
    partial.track(p,out)


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Specify a new output directory")
    run(Path(sys.argv[1]))
