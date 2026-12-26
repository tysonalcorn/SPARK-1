# SPDX-License-Identifier: MIT
"""Separate application of the same route tests to S49F and its numerical yaw comparison."""
import stats
from core import *
def run():
    samples=[]
    for t in data('controller_mass'):
        samples.append(dict(unit=float(t['unit']),growth=0,**{k:float(t[k]) for k in ('kg','x','y','z')},model=t['branch']))
    stats.save=lambda k,rows:save('host_'+k,rows)
    stats.mass_cases(samples)
    from fault import screen
    screen('host_')
    assert len(read_gauge('alternate'))==2335
if __name__=='__main__':run()
