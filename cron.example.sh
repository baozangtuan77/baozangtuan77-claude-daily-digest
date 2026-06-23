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

# ---- 可选 1：推送到飞书/Slack/Discord（把简报直接发到群里）----
# 飞书 webhook 怎么拿：群 → 设置 → 群机器人 → 添加「自定义机器人」→ 复制地址
# python3 "$SCRIPT_DIR/notify.py" "$OUT_DIR/$DATE.md" \
#   --feishu "https://open.feishu.cn/open-apis/bot/v2/hook/你的webhook"

# ---- 可选 2：用 Claude CLI 把原始简报润色成一段叙述 ----
# claude -p "把 $OUT_DIR/$DATE.md 总结成今天的 5 条工作复盘" >> "$OUT_DIR/$DATE-report.md"
