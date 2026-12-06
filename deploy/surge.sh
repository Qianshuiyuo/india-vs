#!/usr/bin/env bash
# Surge 部署：默认同时推主地址和旧地址，保证两个域名版本一致
# 用法: ./deploy/surge.sh [域名...]
set -euo pipefail
cd "$(dirname "$0")/.."

if [ $# -gt 0 ]; then
  DOMAINS=("$@")
else
  DOMAINS=(india-vs2.surge.sh india-vs.surge.sh)
fi

if [ ! -f "$HOME/.netrc" ]; then
  echo "首次使用请先登录：surge login  （邮箱 473799580@qq.com）" >&2
  exit 1
fi

for DOMAIN in "${DOMAINS[@]}"; do
  echo "==> 部署 $DOMAIN"
  script -qec "surge . $DOMAIN" /dev/null | tail -2
done
echo "完成：${DOMAINS[*]}"
