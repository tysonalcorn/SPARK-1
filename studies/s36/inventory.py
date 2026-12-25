import csv
from collections import Counter
q=Counter((r['group'],r['material']) for r in csv.DictReader(open('results/hardware.csv')))
with open('results/module-inventory.csv','w')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['stage','envelope','count','release'])
    w.writerows([(*k,v,0) for k,v in q.items()])
