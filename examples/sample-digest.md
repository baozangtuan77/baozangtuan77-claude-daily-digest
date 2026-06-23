<!-- 这是一份虚构示例，演示产出长相。真实运行时是你自己当天的 session。 -->
<!-- A fictional sample showing the output format. -->

# Daily digest · 2026-06-23 (Tue)

> 3 session(s)

## Sessions

### 09:14-10:02 (41m) Fix login redirect bug
- `09:14` the login page redirects to / instead of /dashboard after auth, find out why
- `09:31` yes that's it. add a test for the redirect target
- `09:58` ship it

### 11:20-12:05 (38m) Add CSV export to reports
- `11:20` add a "download CSV" button to the reports page
- `11:47` the date column should be ISO format, not the locale string
- `12:03` looks good, commit

### 21:30-22:10 (33m) claude-daily-digest
- `21:30` [skill] /init
- `21:34` write a script that turns my Claude Code sessions into a daily digest
- `22:08` add a --git-repo flag so it lists commits too

**Total active time**: ~1h52m

## Git commits (myapp)
- a1b2c3d fix: redirect to /dashboard after login
- d4e5f6a feat: CSV export on reports page
