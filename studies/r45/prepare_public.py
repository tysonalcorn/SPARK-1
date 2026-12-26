"""Build an isolated public replay folder. No network or device I/O.

Usage: python3 studies/r45/prepare_public.py R44_CHECKOUT R39_CHECKOUT NEW_OUTPUT
See PUBLIC.md. Frozen inputs and their original programs remain unchanged.
"""
import csv, hashlib, io, sys, zipfile, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
R44 = '7093402d2629b4ead178030757c29a369f8724f4'
R39 = '242759aabd9d43e75986785785afe4fbe366af1d'
L19_PUBLIC = 'a7365bb004fed71316d5b320d13c1f934bf8b7b09ac8fe99bd41fb2f75acf5bc'
PANEL_PUBLIC = '2856849a2e3e778b9bdbaa1eb12c6114cd57b8e8dc390e1a90f2a439060259db'
S40 = 'ebd70ec304605c3375ce41aead01f885956cc0ba5fba8caa0bc8e0a9f45c440f'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def require(condition, label):
    if not condition:
        raise ValueError(label)

def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode())))

def read(root, name, expected):
    path = (root / name).resolve()
    require(path.is_relative_to(root), name)
    data = path.read_bytes()
    require(sha(data) == expected, 'Unexpected source bytes at ' + name)
    return data

def write(root, name, data):
    path = (root / name).resolve()
    require(path.is_relative_to(root), name)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as fp:
        fp.write(data)

def pack(kind, files, digest):
    stream = io.BytesIO()
    public = kind in ('L19', 'panel')
    with zipfile.ZipFile(stream, 'w') as archive:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, (2000 if public or kind == 'R45' else 2026,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = (0o100644 if public or kind in ('R45','EE41') else 0o600) << 16
            if public:
                archive.writestr(info, data)
            else:
                level = 9 if kind in ('R45','EE41') else 6
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=level)
    result = stream.getvalue()
    require(sha(result) == digest, 'ZIP byte mismatch for '+kind+' with zlib '+zlib.ZLIB_RUNTIME_VERSION)
    return result

def main(old, prior, output):
    roots = {'self': HERE.parents[1], R44:old, R39:prior}
    require(not output.exists() and not any(output.is_relative_to(p) for p in roots.values()),
            'Supply a fresh scratch location outside all three source trees')
    info = {r['id']:r for r in rows(read(HERE,'sources/archives.csv',
        '1600236f52aaaaa2a888b75a669e0b482057470a3d277c7d11f1e5f8eac16628'))}
    order = rows(read(HERE,'sources/members.csv',
        '6547c7d4a30b337013a27ebed70c486775656dd282fa279f24ef165ca5f264dc'))
    members = {key:{} for key in info}
    for r in order:
        key, name = r['source'], r['input_path']
        if r['decision'] == 'excluded':
            require((key, name) == ('L19','REPLAY.md'), 'unexpected exclusion')
            continue
        b = read(roots[r['ref']], r['candidate_path'], r['sha256'])
        require(len(b) == int(r['bytes']), name)
        members[key][name] = b
    results = {}
    for key, source in info.items():
        files = members[key]
        require(len(files) == int(source['members']) - (key == 'L19'), key)
        name, expected = source['name'], source['sha256']
        if key == 'L19':
            name, expected = 'L19-public.zip', L19_PUBLIC
        results[name] = pack(key,files,expected)
        if source['manifest']:
            path = source['manifest']
            results[path] = read(HERE,'sources/'+path,source['manifest_sha256'])
        print(key, len(files), name, expected)
    panel = {n:read(old,'studies/r44/'+n,h) for n,h in (
        ('S40-files.csv','95eb65f3756f5bd00b530d77350dc12cd7386f399fb5d928ab4c8c45bb1a9ed6'),
        ('slice-audit.csv','e8dc3d343219e7b52a2db6cedfc76034943ca9c0d49a3990d0341a2b94b2669c'))}
    prior_inputs = {}
    for row in sorted(rows(panel['S40-files.csv']), key=lambda r:r['path'].split('/')):
        n = row['path']
        data = members['S41'][n]
        require(sha(data) == row['sha256'], n)
        prior_inputs[n] = data
    results['SPARK-1-S40-review.zip'] = pack('S40',prior_inputs,S40)
    results['SPARK-1-R44-panel-public.zip'] = pack('panel',panel,PANEL_PUBLIC)
    for name in ('Cradle.csv','Cradle.zip'):
        results['peers/'+name] = members['G41']['studies/g41/results/'+name]
    results['peers/integrated.zip'] = members['L19']['integrated.zip']
    for name, data in results.items():
        write(output,'checks/inputs/'+name,data)
    for key in ('S41','G41','EE41','L19'):
        for n,data in members[key].items():
            write(output,'study/'+('hardware/head/h48/l19/' if key == 'L19' else '')+n,data)
    # Public copies of three readers pin the two reduced containers by new name and digest.
    # Original readers stay in the restored R45 ZIP. No check or model threshold changes.
    for n, data in members['R45'].items():
        if n in ('packet.py','head/audit.py'):
            for src,dst in ((info['L19']['name'],'L19-public.zip'),(info['L19']['sha256'],L19_PUBLIC)):
                require(data.count(src.encode())==1,n)
                data=data.replace(src.encode(),dst.encode())
        if n == 'panel/check.py':
            for src,dst in (('R44-independent','R44-panel-public'),
                             ('c03d737bc136612c61ffe5eb4b46c574d91a1c8599fa99df305ec01c7c1e195b',PANEL_PUBLIC)):
                require(data.count(src.encode())==1,n)
                data=data.replace(src.encode(),dst.encode())
        if n not in ('SHA256SUMS','README.md'):
            write(output,'checks/'+n,data)
    print('Public replay ready. Use the commands in studies/r45/PUBLIC.md.')

if __name__ == '__main__':
    require(len(sys.argv)==4, __doc__)
    main(*(Path(n).resolve() for n in sys.argv[1:]))
