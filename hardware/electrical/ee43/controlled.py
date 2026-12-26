"""Exact study inputs and catalog planning values. Offline comparisons only."""
import io,csv,sys,hashlib,zipfile
from pathlib import Path
pins={'SPARK-1-G42-frozen.zip':'1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789','SPARK-1-EE42-review.zip':'37cb1b9b12420a995cb400ea2a522e9114ff5bc767fb36fd2f67aa19cf8d4a8a','SPARK-1-L20-review.zip':'0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878','parts.csv':'a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50','assembly.zip':'ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc'}
def read(b):return list(csv.DictReader(io.StringIO(b.decode())))
def archive(b):return zipfile.ZipFile(io.BytesIO(b))
def input_bytes(p,name):
    b=(p/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==pins[name]
    return b
def write(p,k,rs):
    p.mkdir(parents=True,exist_ok=True)
    with (p/(k+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,list(rs[0])+['release'],lineterminator='\n')
        w.writeheader()
        for row in rs:w.writerow({n:round(t,7)if type(t)==float else t for n,t in row.items()}|dict(release=0))
# Wh, kg, mm X/Y/Z, nominal A, continuous A, 2s peak A, OCV stress reference V, cutoff V.
# G21 uses a common 13S sensitivity only. Missing vendor bounds stay unqualified.
packs={'N10':(480,2.8,252,87,87,5,10,20,42,36.4),
       'N15':(720,4.1,257,122,87,7.5,15,30,42,36.4),
       'N20':(960,5.3,262,166,79,10,20,40,42,36.4),
       'H20':(1040,5.8,282,166,74,10,20,40,42*14/13,39.2),
       'G21':(1000,5,365,100,124,None,50,None,42,None),
       'N40':(1920,11.1,300,171,144,20,40,80,42,36.4),
       'N50':(2400,13.8,298,206,145,25,50,100,42,36.4),
       'N60':(2880,16.6,313,247,148,30,60,120,42,36.4)}
