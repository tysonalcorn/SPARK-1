# SPDX-License-Identifier: MIT
from base47 import *
def build():
 D=install(loadG())
 D.update(get('keys'))
 D.update(get('lips'))
 assert len(D)==2162
 return D
if __name__=='__main__':
 D=build()
 save(out/'S47.zip',D)
 print(len(D),'S47 saved',flush=True)
