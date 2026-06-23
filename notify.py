#!/usr/bin/env python3
"""
notify.py — push a digest file to a chat webhook (Feishu / Slack / Discord).

Pure Python stdlib. No dependencies.

Usage:
    python3 notify.py today.md --feishu  "https://open.feishu.cn/open-apis/bot/v2/hook/xxxx"
    python3 notify.py today.md --slack   "https://hooks.slack.com/services/xxxx"
    python3 notify.py today.md --discord "https://discord.com/api/webhooks/xxxx"

如何拿飞书 webhook：飞书群 → 设置 → 群机器人 → 添加「自定义机器人」→ 复制 webhook 地址。

Author: 宝藏团七七 (baozangtuan77) · MIT License
"""
import argparse
import json
import sys
import urllib.request


def main():
    p = argparse.ArgumentParser(description="Push a file to a chat webhook.")
    p.add_argument("file", help="the digest file to send")
    p.add_argument("--feishu", metavar="WEBHOOK", help="Feishu/Lark custom-bot webhook")
    p.add_argument("--slack", metavar="WEBHOOK", help="Slack incoming webhook")
    p.add_argument("--discord", metavar="WEBHOOK", help="Discord webhook")
    a = p.parse_args()

    text = open(a.file, encoding="utf-8").read()

    if a.feishu:
        url, payload = a.feishu, {"msg_type": "text", "content": {"text": text}}
    elif a.slack:
        url, payload = a.slack, {"text": text}
    elif a.discord:
        # Discord caps a message at 2000 chars
        url, payload = a.discord, {"content": text[:1900]}
    else:
        sys.exit("give one of --feishu / --slack / --discord <webhook-url>")

    req = urllib.request.Request(
        url, json.dumps(payload).encode("utf-8"),
        {"Content-Type": "application/json"},
    )
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        print(f"sent ({resp.status})")
    except Exception as e:
        sys.exit(f"push failed: {e}")


if __name__ == "__main__":
    main()
