# Claude 每日工作简报 · baozangtuan77-claude-daily-digest

> 把你的 Claude Code session 自动整理成一份「我今天到底干了啥」的工作简报。
>
> Turn your Claude Code sessions into a daily work digest. What did you actually do today?

一个零依赖的小工具，给 [Claude Code](https://claude.com/claude-code) 重度用户。作者：**宝藏团七七**。

---

## 它解决什么

你一天可能开十几个 Claude Code 对话，跨好几个项目。到了晚上，想回顾"今天都干了啥、花了多少时间、推进了哪些事"——翻聊天记录太累。

这个脚本扫描你当天所有 Claude Code 的 session 日志，提取出：

- **每个 session 你说了什么**（只留你的 prompt，自动清掉系统标签噪音）
- **每段的起止时间和净工作时长**（自动剔除超过 30 分钟的空闲）
- **当天的 git commits**（可选）

输出一份干净的 markdown 简报。**纯本地运行，零依赖，数据不出你的电脑。**

## 前置要求

- **[Claude Code](https://claude.com/claude-code)**：本工具读的是 Claude Code 的本地 session 日志（`~/.claude/projects/`）。你得装了 Claude Code 并用过，才有数据可读。
- **Python 3**：macOS / Linux 一般自带。脚本零依赖，不用 `pip install` 任何东西。
- **飞书 / Slack / Discord 推送**、**Claude CLI 润色**：都是**可选**，要用的话下面各有配置说明（webhook 怎么拿、命令怎么写）。

## 长什么样

见 [`examples/sample-digest.md`](./examples/sample-digest.md)：

```markdown
# Daily digest · 2026-06-23 (Tue)
> 3 session(s)

### 09:14-10:02 (41m) Fix login redirect bug
- `09:14` the login page redirects to / instead of /dashboard after auth, find out why
- `09:58` ship it
...
**Total active time**: ~1h52m
```

## 用法

```bash
git clone https://github.com/baozangtuan77/baozangtuan77-claude-daily-digest.git
cd baozangtuan77-claude-daily-digest

python3 daily_digest.py                  # 今天，所有项目，打印到屏幕
python3 daily_digest.py 2026-06-23       # 指定某天
python3 daily_digest.py --project myapp  # 只看某个项目（目录名包含 myapp）
python3 daily_digest.py --output ~/digests/today.md   # 存成文件
python3 daily_digest.py --git-repo ~/code/myapp       # 顺带列出该 repo 当天 commits
```

只需要 Python 3，无需安装任何依赖。

## 自动每天生成（可选）

把 [`cron.example.sh`](./cron.example.sh) 改成你的路径，加进 crontab：

```cron
57 22 * * * /bin/bash ~/path/to/cron.example.sh
```

它每晚把当天简报存成文件。

## 推送到飞书 / Slack / Discord（可选）

想像作者一样让简报每天自动发到飞书群？用自带的 [`notify.py`](./notify.py)：

```bash
# 飞书 webhook 怎么拿：飞书群 → 设置 → 群机器人 → 添加「自定义机器人」→ 复制地址
python3 notify.py today.md --feishu  "https://open.feishu.cn/open-apis/bot/v2/hook/xxxx"
python3 notify.py today.md --slack   "https://hooks.slack.com/services/xxxx"
python3 notify.py today.md --discord "https://discord.com/api/webhooks/xxxx"
```

把这行加进 `cron.example.sh`（里面已留好注释位置），就成了"每晚自动生成 + 推到群里"。

## 参数

| 参数 | 作用 |
|---|---|
| `date` | 指定日期 `YYYY-MM-DD`，默认今天 |
| `--projects-dir` | Claude Code 项目目录，默认 `~/.claude/projects` |
| `--project` | 只扫目录名包含该字符串的项目 |
| `--output` | 写入文件，默认打印到屏幕 |
| `--git-repo` | 列出该 git 仓库当天 commits（可重复多次） |
| `--idle-gap` | 多少分钟没动算"休息"不算工时，默认 30 |
| `--max-msg-len` | 每条消息截断到 N 字，默认 300 |

## 隐私

脚本只读你本机 `~/.claude/projects` 下的 session 日志，输出到本地。**不联网，不上传任何东西。**

---

## English

A zero-dependency tool that scans your Claude Code session logs for a given day and prints a clean markdown digest: your prompts, active time per session, and git commits. Runs fully locally, nothing leaves your machine. Just `python3 daily_digest.py`. See [`examples/sample-digest.md`](./examples/sample-digest.md).

---

*MIT License © 宝藏团七七（[baozangtuan77](https://github.com/baozangtuan77)）*
