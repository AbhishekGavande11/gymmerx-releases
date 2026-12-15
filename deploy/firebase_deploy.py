#!/usr/bin/env python3
"""Publish docs/ to Firebase Hosting (project gymmerx-dc2b6) using the gcloud login of Cloud Shell.
Usage: python3 deploy/firebase_deploy.py [site-id ...]   (first site id that can be used wins)
       python3 deploy/firebase_deploy.py --redirect https://liftgenie.web.app gymmerx
         (old site: every page 301-forwards to the new address; only the Search Console file stays)"""
import gzip, hashlib, json, os, subprocess, sys, urllib.request, urllib.error
PROJECT = 'gymmerx-dc2b6'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs')
API = 'https://firebasehosting.googleapis.com/v1beta1/'
TOKEN = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()

def call(method, url, body=None, raw=None, ctype='application/json'):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url, data=data, method=method, headers={
        'Authorization': 'Bearer ' + TOKEN, 'Content-Type': ctype, 'x-goog-user-project': PROJECT})
    try:
        with urllib.request.urlopen(req) as r:
            t = r.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        return {'_error': e.code, '_body': e.read().decode()[:400]}

def pick_site(ids):
    for sid in ids:
        r = call('GET', f'{API}projects/{PROJECT}/sites/{sid}')
        if '_error' not in r: return sid
        r = call('POST', f'{API}projects/{PROJECT}/sites?siteId={sid}', {})
        if '_error' not in r: return sid
        print('site', sid, 'not available:', r['_error'], r['_body'][:160])
    sys.exit('No site id could be used.')

args = sys.argv[1:]
redirect = None
if args[:1] == ['--redirect']:
    redirect = args[1].rstrip('/'); args = args[2:]
site = pick_site(args or ['liftgenie', 'liftgenie-app', 'getliftgenie'])
base = f'https://{site}.web.app'
files = {}
for d, _, names in os.walk(ROOT):
    for n in names:
        p = os.path.join(d, n); rel = '/' + os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('/README') or rel == '/.nojekyll': continue
        if redirect and not rel.startswith('/google'): continue
        b = open(p, 'rb').read()
        if n.endswith(('.html', '.xml', '.txt')):
            b = b.replace(b'https://abhishekgavande11.github.io/gymmerx-releases', base.encode())
            if n == '404.html': b = b.replace(b'/gymmerx-releases/', b'/')
        gz = gzip.compress(b, mtime=0)
        files[rel] = (hashlib.sha256(gz).hexdigest(), gz)
v = call('POST', f'{API}sites/{site}/versions', {'config': {'headers': [
    {'glob': '/assets/**', 'headers': {'Cache-Control': 'public, max-age=604800'}},
    {'glob': '/admin/**', 'headers': {'Cache-Control': 'no-cache', 'X-Robots-Tag': 'noindex, nofollow'}}]}
    if not redirect else {'redirects': [{'regex': '^/(?P<p>(?:[^g]|g[^o]|go[^o]).*|g|go|)$',
                                       'statusCode': 301, 'location': redirect + '/:p'}]}})
if '_error' in v: sys.exit(f'create version failed: {v}')
pf = call('POST', f"{API}{v['name']}:populateFiles", {'files': {k: h for k, (h, _) in files.items()}})
if '_error' in pf: sys.exit(f'populate failed: {pf}')
need = set(pf.get('uploadRequiredHashes', []))
for k, (h, gz) in files.items():
    if h in need:
        r = call('POST', f"{pf['uploadUrl']}/{h}", raw=gz, ctype='application/octet-stream')
        if '_error' in r: sys.exit(f'upload {k} failed: {r}')
        need.discard(h)
f = call('PATCH', f"{API}{v['name']}?update_mask=status", {'status': 'FINALIZED'})
if '_error' in f: sys.exit(f'finalize failed: {f}')
rel = call('POST', f"{API}sites/{site}/releases?versionName={v['name']}", {})
if '_error' in rel: sys.exit(f'release failed: {rel}')
print('\nLIVE: ' + base + '/' + (' -> ' + redirect if redirect else '') + '\n')
