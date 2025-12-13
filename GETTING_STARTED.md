# Getting Started with Contributions Insights Toolkit

**Quick start guide**: Learn the essential commands to analyze code review patterns

---

## 1. Simple One-Command Setup (`init` command)

**Complete analysis setup in one command**

```bash
toolkit init owner/repo --period 26W \
  --user <username1>:2025-06-09 \
  --user <username2>:2025-05-13 \
  --user <username3>:2024-08-09 \
  --user <username4>:2022-06-02 \
  --user <username5>:2023-01-01 \
  --user <username6>:2025-06-09 \
  --user <username7>:2025-04-23 \
  --user <username8>:2023-01-01 \
  --user <username9>:2024-01-01 \
  --user <username10>:2023-01-01 \
  --pr-compare <user1>,<user2>,<user3>,<user4> \
  --jira-compare <user1>,<user2>,<user3> \
  --ranking <user1>,<user2>,<user3>,<user4>,<user5>,<user6>,<user7>,<user8>,<user9>,<user10>
```

**What It Does**:
1. ✅ Analyzes all users (each with their own start date, same period)
2. ✅ Generates PR breakdown for each user (quality tiers, metrics)
3. ✅ Generates code review analysis for each user (categorized comments)
4. ✅ Creates PR comparison dashboard
5. ✅ Creates Jira comparison dashboard
6. ✅ Creates multi-engineer ranking
7. ✅ Builds home page linking everything
8. ✅ Saves config to `.toolkit-config.yaml`

---

## 2. Per-User Period Support

**Feature**: Each user gets their own start point, same period length

**Formats Supported**:
1. `username:start-date` - Uses repo-level period
2. `username:start-date:period` - Custom period per user
3. `username:pr=NUMBER` - Starts from PR number
4. `username:pr=NUMBER:period` - PR-based with custom period

**Period Options**: `26W`, `52W`, `6M`, `12M`

**Examples**:
```bash
--user <username1>:2025-06-09           # 26W from June 9
--user <username2>:2025-05-13:52W       # 52W from May 13
--user <username>:pr=30000              # 26W from PR #30000
```

---

## 3. `run` Command

**Feature**: Re-run analysis from saved config

```bash
toolkit run
```

**What It Does**:
- Loads config from `.toolkit-config.yaml`
- Fetches fresh data
- Regenerates all dashboards
- No need to re-type all parameters

---

## 4. Example: Complete Setup Script

**Create a setup script for your team**:

```bash
#!/bin/bash
# setup_team.sh - Complete analysis setup

toolkit init owner/repo --period 26W \
  --user engineer1:2024-01-01 \
  --user engineer2:2024-02-15 \
  --user engineer3:2024-03-20 \
  --pr-compare engineer1,engineer2,engineer3 \
  --jira-compare engineer1,engineer2 \
  --ranking engineer1,engineer2,engineer3
```

**One-Command Execution**:
```bash
chmod +x setup_team.sh
./setup_team.sh
```

**What It Generates**:
- N × PR Breakdown dashboards
- N × Code Review Analysis dashboards
- 1 × PR Comparison dashboard
- 1 × Jira Comparison dashboard (optional)
- 1 × Multi-Engineer Ranking
- 1 × Home page (navigation hub)

---

## 📚 Additional Resources

- **Full Documentation**: [docs/README.md](docs/README.md)
- **Features Guide**: [docs/guides/FEATURES.md](docs/guides/FEATURES.md)
- **Architecture**: [docs/guides/ARCHITECTURE.md](docs/guides/ARCHITECTURE.md)
- **Quality Standards**: [docs/quality/](docs/quality/)

---

**Status**: Production-ready toolkit for code review insights  
**Quality**: 100% (see [docs/quality/01_100_percent_achievement.md](docs/quality/01_100_percent_achievement.md))
