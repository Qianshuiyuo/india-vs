#!/usr/bin/env bash
# GitHub Pages 一键部署（Personal Access Token，classic 勾 repo 即可）
# 用法: GH_TOKEN=ghp_xxx GH_USER=你的用户名 ./deploy/github.sh [仓库名]
set -euo pipefail
cd "$(dirname "$0")/.."

: "${GH_TOKEN:?-缺少 GH_TOKEN}"
: "${GH_USER:?-缺少 GH_USER}"
REPO="${1:-india-vs}"

PY() { python3 - "$@"; }

echo "== 1/3 创建/确认仓库 $GH_USER/$REPO"
GH_TOKEN="$GH_TOKEN" GH_USER="$GH_USER" REPO="$REPO" python3 - <<'PY'
import os, json, urllib.request, urllib.error
tok, user, repo = os.environ['GH_TOKEN'], os.environ['GH_USER'], os.environ['REPO']
def call(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method,
        headers={'Authorization': f'Bearer {tok}', 'Accept': 'application/vnd.github+json',
                 'User-Agent': 'deploy', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

st, body = call('POST', 'https://api.github.com/user/repos',
                {'name': repo, 'description': '印度牙高 VS · 像素格斗', 'private': False, 'auto_init': False})
print('  创建仓库:', st, '(201 新建 / 422 已存在都算通过)')
PY

echo "== 2/3 提交并推送"
rm -rf .git
git init -q -b main
git add -A
git -c user.email="deploy@local" -c user.name="deploy" commit -qm "印度牙高 VS 网站版"
git remote add origin "https://x-access-token:${GH_TOKEN}@github.com/${GH_USER}/${REPO}.git"
git push -q -f -u origin main
echo "  推送完成"

echo "== 3/3 开启 Pages"
GH_TOKEN="$GH_TOKEN" GH_USER="$GH_USER" REPO="$REPO" python3 - <<'PY'
import os, json, urllib.request, urllib.error
tok, user, repo = os.environ['GH_TOKEN'], os.environ['GH_USER'], os.environ['REPO']
def call(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method,
        headers={'Authorization': f'Bearer {tok}', 'Accept': 'application/vnd.github+json',
                 'User-Agent': 'deploy', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]
st, body = call('POST', f'https://api.github.com/repos/{user}/{repo}/pages',
                {'source': {'branch': 'main', 'path': '/'}})
print('  开启 Pages:', st, '(201 已开启 / 409 已存在)')
PY

echo
echo "线上地址: https://${GH_USER}.github.io/${REPO}/   首次构建约 1-2 分钟"
