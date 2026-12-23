#!/usr/bin/env python3
"""fetch-upstream.py [--check]: upstream/SOURCES.tsv lists every font file of upstream/ with the URL it came from, the SHA-256 of the archive and of the file.
  (default)  download each archive (or file) into a temporary directory, verify the archive SHA-256, extract the member, verify the file SHA-256 and compare with the file in the repository.
  --check    only verify that the files of upstream/ match the SHA-256 of SOURCES.tsv (no network; what CI runs on every push).
Nothing downloaded is executed; archives are only read with zipfile."""
import hashlib, io, os, sys, urllib.parse, urllib.request, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); UP = os.path.join(ROOT, 'upstream')
sha = lambda b: hashlib.sha256(b).hexdigest()
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(UP, 'SOURCES.tsv')) if l.strip() and not l.startswith('#')]
check_only = '--check' in sys.argv; bad = 0; cache = {}
for name, url, asha, member, dst, fsha in rows:
    p = os.path.join(UP, name, dst)
    have = sha(open(p, 'rb').read()) if os.path.exists(p) else None
    if have != fsha: print('FAIL %s/%s: sha256 %s != %s' % (name, dst, have, fsha)); bad += 1; continue
    if check_only: continue
    if not asha and url.endswith('/'): url = url + urllib.parse.quote(dst)
    if url not in cache:
        data = urllib.request.urlopen(url).read(); cache[url] = data
        if asha and sha(data) != asha: print('FAIL archive %s sha256 changed' % url); bad += 1; continue
    data = cache[url]
    if asha:
        z = zipfile.ZipFile(io.BytesIO(data))
        member_path = [n for n in z.namelist() if n.endswith(member.split('/', 1)[1])]
        got = z.read(member_path[0]) if member_path else b''
    else: got = data
    if got is not None and sha(got) != fsha: print('FAIL %s/%s: download differs' % (name, dst)); bad += 1
print('%d files, %d failed' % (len(rows), bad)); sys.exit(1 if bad else 0)
