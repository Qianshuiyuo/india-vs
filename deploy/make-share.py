#!/usr/bin/env python3
# 生成源码分享包：/sdcard/Download/DSH-Go/india-vs-share-v<VERSION>/ + .zip
# 用法: python3 deploy/make-share.py [版本号]
import os, re, shutil, sys, zipfile, subprocess

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_ROOT = '/sdcard/Download/DSH-Go'

def ver():
    if len(sys.argv) > 1:
        return sys.argv[1]
    m = re.search(r"APP_VERSION = '([0-9.]+)'", open(os.path.join(SITE, 'index.html'), encoding='utf-8').read())
    return m.group(1)

V = ver()
name = f'india-vs-share-v{V}'
dst = os.path.join(OUT_ROOT, name)
zpath = os.path.join(OUT_ROOT, name + '.zip')

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'serve.sh', 'README.md', 'SHARE.md', 'build-audio-sprites.mjs']
DIRS = ['assets', 'icons', 'vendor', 'deploy']
SKIP = {'.surge', '.wrangler', 'CNAME'}

if os.path.isdir(dst):
    shutil.rmtree(dst)
os.makedirs(dst)

for f in FILES:
    src = os.path.join(SITE, f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(dst, f))
for d in DIRS:
    src = os.path.join(SITE, d)
    if os.path.isdir(src):
        shutil.copytree(src, os.path.join(dst, d))

# 分享包里不需要部署时的本地状态
for junk in ('.surge', '.wrangler', 'CNAME', 'HANDOFF.md'):
    p = os.path.join(dst, junk)
    if os.path.isdir(p):
        shutil.rmtree(p)
    elif os.path.exists(p):
        os.remove(p)

if os.path.exists(zpath):
    os.remove(zpath)
with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, _, files in os.walk(dst):
        for f in sorted(files):
            if f.endswith('.bak'):
                continue
            full = os.path.join(root, f)
            z.write(full, os.path.join(name, os.path.relpath(full, dst)))

def size(p):
    if os.path.isdir(p):
        return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs)
    return os.path.getsize(p)

print(f'version {V}')
print(f'dir  {dst}  {size(dst)/1024:.0f} KB')
print(f'zip  {zpath}  {size(zpath)/1024:.0f} KB')