# SPDX-License-Identifier: MIT
"""One integrated configuration. IDs remain unique, including L27 housing."""
from basis import *
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
def box(q):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(q.wrapped,b,False,False);return b.Get()
