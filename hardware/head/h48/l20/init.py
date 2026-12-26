from pathlib import Path
import zipfile,io,hashlib,sys
src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='7b281afe966d7d966584a2f0bd09af999d00729c67052f0a3aa4a8eab754969f'
with zipfile.ZipFile(src) as z:
    for n in ['G41-trial.zip','core.py','upper-source.csv','peer.csv','G41-installed.csv','integrated.zip','peers/tower.csv','peers/Cradle.csv']:
        z.extract(n,'.')
