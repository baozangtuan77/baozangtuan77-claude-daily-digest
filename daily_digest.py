#!/usr/bin/env python3
"""
claude-daily-digest — turn your Claude Code sessions into a daily work digest.

Scans your Claude Code session logs for a given date, extracts what you actually
did (your prompts, time spent, git commits) and prints a clean markdown digest.

Pure Python stdlib. No dependencies. No data leaves your machine.

Usage:
    python3 daily_digest.py                  # today, all projects, to stdout
    python3 daily_digest.py 2026-06-23       # a specific date
    python3 daily_digest.py --project myapp  # only projects whose dir name contains "myapp"
    python3 daily_digest.py --output digest.md
    python3 daily_digest.py --git-repo ~/code/myapp   # also list that repo's commits

Author: 宝藏团七七 (baozangtuan77) · MIT License
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta

# Claude Code stores per-project session logs here, one .jsonl per session.
DEFAULT_PROJECTS_DIR = os.path.expanduser("~/.claude/projects")


def parse_args():
    p = argparse.ArgumentParser(
        description="Turn your Claude Code sessions into a daily work digest."
    )
    p.add_argument("date", nargs="?", help="YYYY-MM-DD (default: today)")
    p.add_argument("--projects-dir", default=DEFAULT_PROJECTS_DIR,
                   help="Claude Code projects dir (default: ~/.claude/projects)")
    p.add_argument("--project",
                   help="only scan project dirs whose name contains this string")
    p.add_argument("--output", help="write to this file (default: stdout)")
    p.add_argument("--git-repo", action="append", default=[], metavar="PATH",
                   help="also list this git repo's commits for the day (repeatable)")
    p.add_argument("--max-msg-len", type=int, default=300,
                   help="truncate each message to N chars (default: 300)")
    p.add_argument("--idle-gap", type=int, default=30,
                   help="minutes of silence that counts as a break, not work (default: 30)")
    return p.parse_args()


def get_target_date(s):
    return datetime.strptime(s, "%Y-%m-%d").date() if s else datetime.now().date()


def clean_message(text):
    """Strip Claude Code's injected system tags and noise, keep the human intent."""
    for tag in ("ide_opened_file", "ide_selection", "task-notification",
                "local-command-caveat", "local-command-stdout", "system-reminder"):
        text = re.sub(rf"<{tag}>.*?</{tag}>", "", text, flags=re.DOTALL)
    m = re.search(r"<command-name>(/[^<]+)</command-name>", text)
    if m:
        text = f"[skill] {m.group(1)}"
    if text.startswith("This session is being continued"):
        text = "[continued session]"
    text = re.sub(r"\[Image:[^\]]+\]", "[image]", text)
    if "Base directory for this skill" in text:
        text = "[loaded skill]"
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\[Request interrupted[^\]]*\]", "", text).strip()
    return text


def extract_sessions(projects_dir, target_date, project_filter, max_msg_len):
    """Pull the target day's user messages out of every session jsonl."""
    sessions = []
    for fpath in glob.glob(os.path.join(projects_dir, "*", "*.jsonl")):
        proj = os.path.basename(os.path.dirname(fpath))
        if project_filter and project_filter not in proj:
            continue
        # cheap pre-filter: file touched within 2 days of the target
        mtime = datetime.fromtimestamp(os.path.getmtime(fpath)).date()
        if abs((mtime - target_date).days) > 2:
            continue

        msgs, title = [], ""
        try:
            with open(fpath, encoding="utf-8") as f:
                for line in f:
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if obj.get("type") == "ai-title":
                        title = obj.get("title", "")
                        continue
                    if obj.get("type") != "user":
                        continue
                    ts_str = obj.get("timestamp", "")
                    if not ts_str:
                        continue
                    try:
                        # timestamps are UTC; convert to the machine's local time
                        ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00")).astimezone()
                    except Exception:
                        continue
                    if ts.date() != target_date:
                        continue
                    content = obj.get("message", {}).get("content", "")
                    if isinstance(content, list):
                        content = " ".join(
                            c["text"] for c in content
                            if isinstance(c, dict) and c.get("type") == "text"
                        )
                    if not isinstance(content, str):
                        continue
                    content = clean_message(content)
                    if not content or len(content) < 5:
                        continue
                    msgs.append({"ts": ts, "time": ts.strftime("%H:%M"),
                                 "text": content[:max_msg_len]})
        except Exception as e:
            print(f"  skip {os.path.basename(fpath)}: {e}", file=sys.stderr)
            continue

        if msgs:
            msgs.sort(key=lambda x: x["ts"])
            sessions.append({
                "project": proj,
                "title": title,
                "messages": msgs,
                "start": msgs[0]["time"],
                "end": msgs[-1]["time"],
                "start_ts": msgs[0]["ts"],
                "end_ts": msgs[-1]["ts"],
            })
    sessions.sort(key=lambda x: x["start_ts"])
    return sessions


def calc_duration(messages, idle_gap):
    """Active minutes = sum of gaps, with gaps > idle_gap counted as a short switch."""
    if len(messages) < 2:
        return 5
    total = 0
    for i in range(1, len(messages)):
        gap = (messages[i]["ts"] - messages[i - 1]["ts"]).total_seconds() / 60
        total += gap if gap <= idle_gap else 5
    return max(5, total)


def get_git_commits(repo, target_date):
    d = target_date.strftime("%Y-%m-%d")
    nd = (target_date + timedelta(days=1)).strftime("%Y-%m-%d")
    try:
        r = subprocess.run(
            ["git", "log", f"--since={d}", f"--until={nd}", "--oneline", "--all"],
            cwd=repo, capture_output=True, text=True, timeout=10,
        )
        return [ln for ln in r.stdout.strip().split("\n") if ln]
    except Exception:
        return []


def format_output(target_date, sessions, commits_by_repo, idle_gap):
    wd = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][target_date.weekday()]
    out = [f"# Daily digest · {target_date} ({wd})", "",
           f"> {len(sessions)} session(s)", "", "## Sessions", ""]
    total = 0
    for s in sessions:
        dur = calc_duration(s["messages"], idle_gap)
        total += dur
        h, m = int(dur // 60), int(dur % 60)
        ds = f"{h}h{m:02d}m" if h else f"{m}m"
        label = s["title"] or s["project"]
        out += [f"### {s['start']}-{s['end']} ({ds}) {label}", ""]
        seen = set()
        for msg in s["messages"]:
            key = msg["text"][:50]
            if key in seen:
                continue
            seen.add(key)
            if msg["text"] in ("[loaded skill]", "[continued session]", "/compact"):
                continue
            out.append(f"- `{msg['time']}` {msg['text']}")
        out.append("")
    th, tm = int(total // 60), int(total % 60)
    out.append(f"**Total active time**: ~{th}h{tm:02d}m")
    for repo, commits in commits_by_repo.items():
        if commits:
            out += ["", f"## Git commits ({os.path.basename(os.path.abspath(repo))})", ""]
            out += [f"- {c}" for c in commits]
    out.append("")
    return "\n".join(out)


def main():
    a = parse_args()
    target = get_target_date(a.date)
    print(f"Extracting {target} ...", file=sys.stderr)
    sessions = extract_sessions(a.projects_dir, target, a.project, a.max_msg_len)
    commits_by_repo = {r: get_git_commits(r, target) for r in a.git_repo}
    output = format_output(target, sessions, commits_by_repo, a.idle_gap)

    if a.output:
        d = os.path.dirname(os.path.abspath(a.output))
        os.makedirs(d, exist_ok=True)
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Wrote {a.output}  ({len(sessions)} sessions)", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
