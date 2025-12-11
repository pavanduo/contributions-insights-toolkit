# 🚀 Sharing Guide - Contributions Insights Toolkit

## ✅ Ready to Share Status

**Current Status:** ⚠️ **NEEDS CLEANUP** before sharing

This toolkit is designed to be **generic and reusable** by any engineer, but requires cleanup of user-specific data first.

---

## 🔒 What MUST Stay Local (Never Commit)

### 1. User Data Folders
```
data/                           # All PR/comment data (14.8 MB)
├── pavanduo/                   # Your personal data
├── abhijit90-eng/              # Other engineers' data
├── Bhumik/
├── Yunze-Li-H1/
└── ...

data_temp/                      # Temporary processing files
staff_engineers_data.json       # Compiled comparison data
```

### 2. Generated Outputs
```
output/                         # All generated HTML dashboards
├── dashboards/                 # PR breakdowns
├── analysis/                   # Code review guides
├── comparison/                 # Comparison dashboards
├── jira/                       # Jira dashboards
├── index.html                  # Home page
└── staff_comparison.html       # Staff ranking
```

### 3. Build Artifacts
```
*.egg-info/                     # Python build artifacts
__pycache__/                    # Python bytecode
*.pyc, *.pyo                    # Compiled Python
```

### 4. IDE/OS Files
```
.vscode/                        # VS Code settings
.idea/                          # PyCharm settings
.DS_Store                       # macOS files
```

### 5. Secrets & Credentials
```
.env                            # Environment variables
tokens.json                     # API tokens
credentials.json                # OAuth credentials
```

---

## 📦 What SHOULD Be Shared

### 1. Core Source Code
```
src/                            # All Python source code
├── analyzers/                  # Comment analysis logic
├── fetchers/                   # GitHub/Jira data fetching
├── generators/                 # HTML generation
├── storage/                    # Data management
└── cli.py                      # Command-line interface
```

### 2. Configuration
```
config/                         # Configuration files
└── default.yaml                # Default settings
```

### 3. Package Files
```
setup.py                        # Package setup
requirements.txt                # Dependencies
README.md                       # Main documentation
```

### 4. Documentation
```
ARCHITECTURE.md                 # Architecture overview
FEATURES.md                     # Features documentation
SHARING_GUIDE.md                # This file
```

### 5. Templates & Static Assets (if any)
```
templates/                      # HTML templates (if used)
static/                         # CSS/JS assets (if used)
```

---

## 🧹 Cleanup Before Sharing

### Automated Cleanup Script

Run this command to clean up before committing:

```bash
cd ~/Workspace/"PR Analysis 2025-26"/contributions-insights-toolkit

# Remove backup files
rm -f master_detail_template.html
rm -f master_detail_template_fixed.html
rm -f src/generators/*_backup.py
rm -f src/generators/*_old.py

# Remove build artifacts
rm -rf *.egg-info
rm -rf build/
rm -rf dist/

# Remove old data folders
rm -rf data/pavanduo_OLD_*
```

### Manual Verification

1. **Check for hardcoded paths:**
   ```bash
   grep -r "/Users/pavan" src/
   grep -r "~/Workspace" src/
   ```

2. **Check for sensitive data:**
   ```bash
   grep -r "ghp_" .           # GitHub tokens
   grep -r "Bearer" .         # API tokens
   ```

3. **Verify .gitignore is working:**
   ```bash
   git status
   # Should NOT show data/, output/, or *.egg-info/
   ```

---

## 🎯 For Other Engineers to Use

### Prerequisites
```bash
# 1. Install Python 3.9+
python3 --version

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install the package
pip install -e .

# 4. Verify installation
cit --help
```

### Configuration Required

1. **GitHub Authentication:**
   ```bash
   gh auth login
   # OR set GITHUB_TOKEN environment variable
   ```

2. **Jira Authentication (optional):**
   ```yaml
   # config/default.yaml
   jira:
     server: "https://your-company.atlassian.net"
     email: "user@company.com"
     # API token from: https://id.atlassian.com/manage-profile/security/api-tokens
   ```

3. **Repository Configuration:**
   ```yaml
   # config/default.yaml
   github:
     repo: "owner/repo-name"  # Change to your repo
   ```

### Basic Usage

```bash
# Generate full analysis for a user
cit case-study --user <github-username>

# Or step by step:
cit fetch --user <github-username> --since 2025-01-01
cit analyze --user <github-username>
cit pr-breakdown --user <github-username>
cit code-review-analysis --user <github-username>

# Generate home page
cit home --user <github-username>
```

---

## 🔐 Security Checklist

Before sharing (via Git, zip, or any method):

- [ ] `.gitignore` file exists and is comprehensive
- [ ] `data/` folder is NOT included (14.8 MB)
- [ ] `output/` folder is NOT included
- [ ] No `*.egg-info/` folders present
- [ ] No hardcoded paths (`/Users/pavan`, etc.)
- [ ] No API tokens or secrets in code
- [ ] No `.env` or `tokens.json` files
- [ ] Backup files removed (`*_backup.py`, `*_old.py`)
- [ ] Old test files removed (`master_detail_template*.html`)

---

## 📊 What Gets Generated (User-Specific)

When an engineer runs the toolkit, they will generate their own:

```
output/
├── index.html                  # Their personal home dashboard
├── dashboards/
│   └── pr_breakdown_<user>.html
├── analysis/
│   └── code_review_analysis_<user>.html
├── comparison/
│   └── index.html              # If comparing multiple engineers
├── jira/
│   ├── jira_<user>.html
│   └── jira_comparison.html
└── staff_comparison.html       # If generating staff ranking
```

All generated files reference `data/<username>/` which is also user-specific and local.

---

## 🎁 Sample Data (Optional)

If you want to include a demo, create:

```
sample_data/
└── demo_user/
    ├── metadata.json
    ├── raw_comments.json (first 5 PRs)
    ├── analyzed_comments.json
    └── README.md (explains this is sample data)
```

Update `.gitignore` to allow this:
```
!sample_data/
```

---

## 📝 Summary

### Keep Local
- ✅ All `data/` folders
- ✅ All `output/` folders  
- ✅ Build artifacts
- ✅ IDE settings
- ✅ Secrets/tokens

### Share
- ✅ All `src/` code
- ✅ `config/` files
- ✅ `setup.py` & `requirements.txt`
- ✅ Documentation
- ✅ `.gitignore`

### Before Sharing
- ✅ Run cleanup script
- ✅ Verify `.gitignore` works
- ✅ Check for hardcoded paths
- ✅ Remove backup files
- ✅ Test with fresh clone

---

## 🚀 Ready to Share Checklist

1. Run cleanup script
2. Commit `.gitignore`
3. Verify `git status` shows only code files
4. Test installation on clean environment
5. Update README with clear usage instructions
6. Share via:
   - Git repository (internal)
   - Zip file (without data/ and output/)
   - Documentation link

**The toolkit is designed to work for ANY engineer at ANY company with ANY repo!** 🎉

