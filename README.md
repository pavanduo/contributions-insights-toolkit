# Contributions Insights Toolkit

[![Code Quality](https://img.shields.io/badge/Code%20Quality-100%25-brightgreen?style=flat-square)](docs/quality/08_100_percent_achievement.md)
[![CI/CD](https://github.com/pavanduo/contributions-insights-toolkit/workflows/Quality%20Check/badge.svg)](https://github.com/pavanduo/contributions-insights-toolkit/actions)
[![Tests](https://img.shields.io/badge/Tests-141%20passing-brightgreen?style=flat-square)](tests/)
[![SOLID](https://img.shields.io/badge/SOLID-5%2F5-brightgreen?style=flat-square)](docs/quality/01_solid_principles_coverage.md)
[![Class Cohesion](https://img.shields.io/badge/Cohesion-68%2F68%20Classes-brightgreen?style=flat-square)](docs/quality/06_class_cohesion.md)
[![GoF Patterns](https://img.shields.io/badge/GoF%20Patterns-11%2F11-brightgreen?style=flat-square)](docs/quality/04_design_patterns_coverage.md)
[![Implementation Patterns](https://img.shields.io/badge/Kent%20Beck-28%2F28%20Python-brightgreen?style=flat-square&logo=python)](docs/quality/05_implementation_patterns_coverage.md)
[![File Compliance](https://img.shields.io/badge/Files-100%25%20%E2%89%A4100L-brightgreen?style=flat-square)](docs/quality/09_pre_commit_checklist.md)
[![Method Compliance](https://img.shields.io/badge/Methods-100%25%20%E2%89%A415L-brightgreen?style=flat-square)](docs/quality/09_pre_commit_checklist.md)
[![Uncle Bob Ideal](https://img.shields.io/badge/Uncle%20Bob-100%25%20%E2%89%A45%2F%E2%89%A410-brightgreen?style=flat-square)](docs/quality/09_pre_commit_checklist.md)
[![Cyclomatic Complexity](https://img.shields.io/badge/Complexity-100%25%20Grade%20A-brightgreen?style=flat-square)](docs/quality/09_pre_commit_checklist.md)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square)](requirements.txt)

Analyze GitHub PRs, code reviews, and Jira tickets across your engineering team.  
Generate personalized coding standards checklists from real review patterns.  
Compare engineers, rank performance, and visualize quality trends.  
Reference implementation demonstrating 50+ textbook software engineering concepts at 100%.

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
✨ 100% Code Quality • Zero Technical Debt • 141 Tests Passing • SOLID Throughout • 68/68 Classes with Single Responsibility

**Patterns & Principles:**  
📐 11/11 GoF Design Patterns • 28/28 Kent Beck Patterns (Python) • Clean Code Adherence • Uncle Bob's 17 Chapters • 100% Cohesion

**Low Cognitive Load (Uncle Bob Ideal):**  
🧠 All Files ≤100 Lines • Public Methods ≤5 Lines • Private Methods ≤10 Lines • 100% Grade A Complexity • SLAP Throughout • Zero God Classes

**Architecture & Production:**  
🏗️ Layered Architecture • Type-Safe (Pydantic) • Automated Quality Checks • CI/CD Pipeline • Comprehensive Docs

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details

---

## 🧠 Cognitive Load Analysis

**Low Cognitive Load = Easy to Understand Code**

### What We Achieved (100% Compliance):

| Metric | Result | Details |
|--------|--------|---------|
| 🎯 **Uncle Bob Methods** | 371/371 (100%) | Public ≤5 lines, Private ≤10 lines |
| 🏗️ **Class Cohesion** | 68/68 (100%) | Every class has single responsibility |
| 📊 **Cyclomatic Complexity** | 427/427 Grade A | All methods simple, no complex code |

### Key Benefits:
- 📖 **Every method fits on screen** - no scrolling needed
- 🧠 **Minimal cognitive load** - easy to understand at a glance
- 🚀 **Fast onboarding** - new developers productive immediately
- ✨ **Zero technical debt** - no God classes, no long methods

### 📚 Detailed Documentation:
- **[Uncle Bob Methods](docs/quality/09_pre_commit_checklist.md)** - Enforcement & compliance details
- **[Clean Code Book Adherence](docs/quality/02_clean_code_adherence.md)** - All 17 chapters analysis
- **[Class Cohesion Analysis](docs/quality/06_class_cohesion.md)** - SRP & design patterns breakdown
- **[All Concepts Achieved](docs/quality/00_all_concepts_achieved.md)** - Complete 50-concept overview

