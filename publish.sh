#!/usr/bin/env bash
# 一条命令把 lunar-power 发到公网：建库 → 推送 → 开 Pages → 验证 200
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
cd "$(dirname "$0")"
OWNER="yushi-design156"; REPO="lunar-power"; BRANCH="main"

echo "1/5 登录检查"
gh auth status >/dev/null 2>&1 || { echo "未登录：先跑 gh auth login"; exit 2; }

echo "2/5 建库（已存在则跳过）"
if ! gh repo view "$OWNER/$REPO" >/dev/null 2>&1; then
  gh repo create "$OWNER/$REPO" --public --description "Lunar south pole power simulator + satellite pass/conflict pipeline"
fi
git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$OWNER/$REPO.git"

echo "3/5 提交 + 推送"
git add -A
git diff --cached --quiet || git commit -m "publish: day-1 pass pipeline + single-page simulator"
git push -u origin "$BRANCH"

echo "4/5 开 Pages（/docs）"
if ! gh api "repos/$OWNER/$REPO/pages" >/dev/null 2>&1; then
  gh api -X POST "repos/$OWNER/$REPO/pages" \
    -f 'source[branch]='"$BRANCH" -f 'source[path]=/docs' >/dev/null || true
fi

echo "5/5 等页面 200"
URL="https://$OWNER.github.io/$REPO/"
for i in $(seq 1 30); do
  code=$(curl -s -o /dev/null -m 10 -w '%{http_code}' "$URL" || true)
  echo "  $i: $code"
  [ "$code" = "200" ] && { echo "上线：$URL"; ~/bin/ship >/dev/null 2>&1 || true; exit 0; }
  sleep 10
done
echo "超时：去 https://github.com/$OWNER/$REPO/settings/pages 看构建日志"
exit 1
