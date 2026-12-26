"""Read-only, digest controlled study inputs. No device, internet or file discovery."""
import io,csv,zipfile,sys,hashlib
from pathlib import Path
src,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
pins={
'SPARK-1-EE43-review.zip':'ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce',
'SPARK-1-G43-frozen.zip':'ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd',
'SPARK-1-L21-review.zip':'de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86',
'SPARK-1-S43-review.zip':'94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f',
'SPARK-1-S43-L21-review.zip':'1311fa285391f181fc99232c5a265f3550c0624326b6b6af9c59c17470f2d44d',
'SPARK-1-R46-trade.zip':'86865a1c56de8f96034d85bc94e3365fac0d0888d62898b3a07dd224ae390d05'}
def load(tag):
    name='SPARK-1-'+tag+'.zip'
    p=src/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==pins[name]
    return zipfile.ZipFile(p)
def rows(data):return list(csv.DictReader(io.StringIO(data.decode())))
def write(name,table):
    with open(out/(name+'.csv'),'w',newline='')as f:
        w=csv.DictWriter(f,list(table[0])+['release'],lineterminator='\n')
        w.writeheader()
        for item in table:w.writerow({k:round(x,7)if isinstance(x,float)else x for k,x in item.items()}|dict(release=0))
# envelope in case product order. 10 mm all sides is a comparison, not an enclosure.
packs={'N20':(960,5.3,262,166,79,10,20,40),'N25':(1200,6.8,262,200,82,12.5,25,50),
       'N30':(1440,8.1,261,232,81,15,30,60),'N40':(1920,11.1,300,171,144,20,40,80),
       'B60':(2880,12.5,300,175,150,None,60,None)}
