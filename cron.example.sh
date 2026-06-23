#!/usr/bin/env bash
# 每天自动生成当天的 Claude Code 工作简报。
# 用法：改下面的路径，然后加进 crontab：
#   57 22 * * * /bin/bash ~/path/to/cron.example.sh
#
# 注意：cron 的 PATH 很精简，python3 / claude 的路径可能要写全或在这里补 PATH。
set -e
export PATH="/usr/local/bin:/opt/homebrew/bin:$HOME/.npm-global/bin:$PATH"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DATE=$(date +%Y-%m-%d)
OUT_DIR="$HOME/claude-digests"        # 改成你想存的位置
mkdir -p "$OUT_DIR"

python3 "$SCRIPT_DIR/daily_digest.py" "$DATE" --output "$OUT_DIR/$DATE.md"
echo "digest written to $OUT_DIR/$DATE.md"

# ---- 可选配方 1：用 Claude CLI 把原始简报润色成一段叙述 ----
# claude -p "把 $OUT_DIR/$DATE.md 总结成今天的 5 条工作复盘" >> "$OUT_DIR/$DATE-report.md"

# ---- 可选配方 2：推送通知到你自己的 webhook（Slack / Discord / 飞书…）----
# curl -s -X POST "$YOUR_WEBHOOK_URL" \
#   -H "Content-Type: application/json" \
#   -d "{\"text\": \"今天的工作简报好了：$OUT_DIR/$DATE.md\"}"
