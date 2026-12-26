# SPDX-License-Identifier: MIT
"""Exact inputs for the G43 comparison. Read local archives without extracting vendor files."""
from pathlib import Path
from hashlib import sha256
import sys, csv, io, zipfile, math
PINS = {
    "corner43.csv":"bac1c6c12f1a2c3af05b701ba0a09ff3fdddf85b1fa0e2384e79c2b01e181670",
    "corner43.zip":"a31d85b506a16c036c295723f9710bd12cb9eab3bb7f8ed132cd06947f6cbd6f",
    "panel43.csv":"7667473f83257171a393b60c4e7dd24dd98408efbe13e7ded6877da380bb8405",
    "panel43.zip":"e78e89ecf7a944872850b0a461182d17374bca303d9d14270a534c954571ee99",
    "SPARK-1-L20-review.zip":"0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878",
    "SPARK-1-EE42-review.zip":"37cb1b9b12420a995cb400ea2a522e9114ff5bc767fb36fd2f67aa19cf8d4a8a",
    "SPARK-1-G42-frozen.zip":"1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789",
    "SPARK-1-S42-review.zip":"83417a844a1e21a5525c969d9f52fba3e39832790b431cb9ebde1483e5ed5305",
    "parts.csv":"a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50",
    "assembly.zip":"ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc"
}
def get(folder,name):
    b=(Path(folder)/name).read_bytes()
    if sha256(b).hexdigest()!=PINS[name]: raise ValueError(name)
    return b
def read(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
def member(folder,short,inner):
    archive=next(a for a in PINS if short in a)
    with zipfile.ZipFile(io.BytesIO(get(folder,archive))) as z:
        return z.read(inner)
def write(out,name,items):
    out=Path(out)
    out.mkdir(exist_ok=True,parents=True)
    rows=list(items)
    assert rows
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,list(rows[0].keys())+['release'],lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()}|{'release':0})
    print(name,len(rows),flush=True)
