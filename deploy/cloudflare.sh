#!/usr/bin/env bash
# Cloudflare Pages 一键部署
# 用法: CLOUDFLARE_API_TOKEN=xxx CLOUDFLARE_ACCOUNT_ID=yyy ./deploy/cloudflare.sh [项目名]
set -euo pipefail
cd "$(dirname "$0")/.."

: "${CLOUDFLARE_API_TOKEN:?-缺少 CLOUDFLARE_API_TOKEN}"
: "${CLOUDFLARE_ACCOUNT_ID:?-缺少 CLOUDFLARE_ACCOUNT_ID}"
PROJECT="${1:-india-vs}"

echo "== 1/2 确保项目存在: $PROJECT"
if ! wrangler pages project list 2>/dev/null | grep -q "$PROJECT"; then
  wrangler pages project create "$PROJECT" --production-branch main 2>&1 | tail -3 || true
fi

echo "== 2/2 上传站点（当前目录）"
wrangler pages deploy . --project-name "$PROJECT" --branch main --commit-dirty=true

echo
echo "线上地址: https://${PROJECT}.pages.dev"
