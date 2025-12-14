# Contributions Insights Toolkit

[![Code Quality](https://img.shields.io/badge/Code%20Quality-100%25-brightgreen?style=flat-square)](docs/quality/01_100_percent_achievement.md)
[![CI/CD](https://github.com/pavanduo/contributions-insights-toolkit/workflows/Quality%20Check/badge.svg)](https://github.com/pavanduo/contributions-insights-toolkit/actions)
[![Tests](https://img.shields.io/badge/Tests-141%20passing-brightgreen?style=flat-square)](tests/)
[![SOLID](https://img.shields.io/badge/SOLID-5%2F5-brightgreen?style=flat-square)](docs/quality/03_solid_principles_coverage.md)
[![GoF Patterns](https://img.shields.io/badge/GoF%20Patterns-11%2F11-brightgreen?style=flat-square)](docs/quality/04_design_patterns_coverage.md)
[![Implementation Patterns](https://img.shields.io/badge/Kent%20Beck-28%2F28%20Python-brightgreen?style=flat-square&logo=python)](docs/quality/05_implementation_patterns_coverage.md)
[![File Compliance](https://img.shields.io/badge/Files-100%25%20%E2%89%A4100L-brightgreen?style=flat-square)](docs/quality/07_pre_commit_checklist.md)
[![Method Compliance](https://img.shields.io/badge/Methods-100%25%20%E2%89%A415L-brightgreen?style=flat-square)](docs/quality/07_pre_commit_checklist.md)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square)](requirements.txt)

**Analyze engineering contributions across GitHub PRs, code reviews, and Jira tickets.**

Generate actionable insights with beautiful interactive dashboards. Perfect for tracking engineering quality and growth.

---

## 🚀 Quick Start

```bash
# Install
pip install -e .

# Analyze your team (scales to any number of engineers)
toolkit init owner/repo --period 26W \
  --user user1:2025-06-09 \
  --user user2:2024-08-15 \
  --user user3:pr=40000 \
  ... \
  --user userN:2023-01-01 \
  --pr-compare user1,user2,user3 \
  --jira-compare user1,user2 \
  --ranking user1,user2,user3,...,userN
```

**Generates:** PR breakdowns, code review analysis, comparisons, ranking, home page


---

## 📚 Documentation

- **[Getting Started](getting_started.md)** - Installation & usage guide
- **[Documentation Hub](docs/)** - Complete guides, patterns, and quality docs

---

## 💎 What Makes This Special

**Quality & Standards:**  
✨ 100% Code Quality • Zero Technical Debt • 141 Tests Passing • SOLID Throughout

**Patterns & Principles:**  
📐 11/11 GoF Design Patterns • 28/28 Kent Beck Patterns (Python) • Clean Code Adherence • Uncle Bob's 17 Chapters

**Low Cognitive Load:**  
🧠 All Files ≤100 Lines • All Methods ≤15 Lines • SLAP Throughout • Meaningful Names • Easy to Understand

**Architecture & Production:**  
🏗️ Layered Architecture • Type-Safe (Pydantic) • Automated Quality Checks • CI/CD Pipeline • Comprehensive Docs

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details

---

## 🧠 Cognitive Load Analysis

### Uncle Bob's Method Size Ideal

**From "Clean Code" Chapter 3:**
- Public methods: ≤5 lines (interface methods, should delegate)
- Private methods: ≤10 lines (implementation details)

### Our Compliance

| Metric | Public | Private | Combined |
|--------|--------|---------|----------|
| **Total Methods** | 141 | 95 | 236 |
| **Average Size** | 5.6 lines | 6.3 lines | 5.9 lines |
| **Median Size** | 4 lines | 5 lines | 5 lines |
| **Max Size** | 14 lines | 15 lines | 15 lines |
| **Uncle Bob Ideal** | 88/141 (62.4%) | 85/95 (89.5%) | **173/236 (73.3%)** ✅ |
| **Our Standard (≤15)** | 141/141 (100%) | 95/95 (100%) | **236/236 (100%)** ✅ |

### Refactoring Achievements

Successfully refactored to Uncle Bob's ideal:
1. ✅ **validation.py** - Split into 3 files (validation, checkers, helpers)
2. ✅ **user_data_manager.py** - All 5 public methods ≤5 lines
3. ✅ **filter_chain.py** - All 4 public methods ≤5 lines  
4. ✅ **bot_filter.py** - All 3 public methods ≤5 lines
5. ✅ **pattern_filter.py** - All 3 public methods ≤5 lines

**Result:** 22 public methods refactored to ≤5 lines, improving Uncle Bob compliance from 67.1% → 73.3% (+6.2%)

