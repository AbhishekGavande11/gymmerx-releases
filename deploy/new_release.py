#!/usr/bin/env python3
"""Put a new signed APK on the website.
Usage: python3 deploy/new_release.py path/to/LiftGenie-Version-N.apk [N]
Copies the APK to LiftGenie.apk and GymmerX.apk (old links) and updates the
file size and SHA-256 on the website and in README.md. The website shows no
version numbers (only "LiftGenie"); the "What's new" text is written by hand."""
import hashlib, os, re, shutil, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
apk = sys.argv[1]
label = sys.argv[2] if len(sys.argv) > 2 else ''
readme_p, index_p = os.path.join(root, 'README.md'), os.path.join(root, 'docs', 'index.html')
readme, index = open(readme_p).read(), open(index_p).read()
old_sha = re.search(r'SHA-256: `([0-9a-f]{64})`', readme).group(1)
data = open(apk, 'rb').read()
sha = hashlib.sha256(data).hexdigest()
mb = f'{round(len(data) / 1e6)} MB'
for name in ('LiftGenie.apk', 'GymmerX.apk'):
    if os.path.abspath(apk) != os.path.abspath(os.path.join(root, name)):
        shutil.copyfile(apk, os.path.join(root, name))

def bump(s):
    # The "What's new" section stays as it is: you rewrite it by hand.
    out = []
    for line in s.split('\n'):
        if "What's new" not in line:
            line = re.sub(r'\b\d{2,3} MB\b', mb, line.replace(old_sha, sha))
        out.append(line)
    return '\n'.join(out)
open(readme_p, 'w').write(bump(readme))
open(index_p, 'w').write(bump(index))
print(f'Website now offers the new APK {label} ({mb}, SHA-256 {sha}).')
