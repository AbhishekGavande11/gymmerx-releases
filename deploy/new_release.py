#!/usr/bin/env python3
"""Put a new signed APK on the website.
Usage: python3 deploy/new_release.py path/to/LiftGenie-vX.Y.Z.apk X.Y.Z
Copies the APK to LiftGenie.apk and GymmerX.apk (old links) and updates the
version number, file size and SHA-256 on the website and in README.md.
The "What's new" text in docs/index.html is written by hand."""
import hashlib, os, re, shutil, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
apk, new = sys.argv[1], sys.argv[2]
if not re.fullmatch(r'\d+\.\d+\.\d+', new): sys.exit('Version must look like 1.14.0')
readme_p, index_p = os.path.join(root, 'README.md'), os.path.join(root, 'docs', 'index.html')
readme, index = open(readme_p).read(), open(index_p).read()
old = re.search(r'version (\d+\.\d+\.\d+)', readme).group(1)
old_sha = re.search(r'SHA-256: `([0-9a-f]{64})`', readme).group(1)
data = open(apk, 'rb').read()
sha = hashlib.sha256(data).hexdigest()
mb = f'{round(len(data) / 1e6)} MB'
for name in ('LiftGenie.apk', 'GymmerX.apk'):
    if os.path.abspath(apk) != os.path.abspath(os.path.join(root, name)):
        shutil.copyfile(apk, os.path.join(root, name))

def bump(s):
    # The "What's new" heading and its intro sentence stay as they are: you rewrite them by hand.
    out = []
    for line in s.split('\n'):
        if "What's new" not in line and ' brings ' not in line:
            line = re.sub(r'\b\d{2} MB\b', mb, line.replace(old, new).replace(old_sha, sha))
        out.append(line)
    return '\n'.join(out)
readme = bump(readme)
open(readme_p, 'w').write(readme)
open(index_p, 'w').write(bump(index))
print(f'Website now offers version {new} ({mb}, SHA-256 {sha}). Old version was {old}.')
