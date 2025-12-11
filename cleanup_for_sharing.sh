#!/bin/bash

# ============================================================================
# Cleanup Script for Sharing Contributions Insights Toolkit
# ============================================================================
# This script removes user-specific data and temporary files before sharing
# the toolkit with other engineers.
#
# Usage: ./cleanup_for_sharing.sh
# ============================================================================

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════════════════╗"
echo "║     🧹 CLEANUP FOR SHARING                                            ║"
echo "╚════════════════════════════════════════════════════════════════════════╝"
echo ""

# Check if we're in the right directory
if [ ! -f "setup.py" ]; then
    echo "❌ ERROR: Please run this script from the toolkit root directory"
    exit 1
fi

echo "📋 Starting cleanup process..."
echo ""

# ============================================================================
# 1. REMOVE BACKUP FILES
# ============================================================================
echo "🗑️  Step 1: Removing backup/temp files..."

files_to_remove=(
    "master_detail_template.html"
    "master_detail_template_fixed.html"
    "src/generators/code_review_analysis_generator_backup.py"
    "src/generators/comparison_generator_old.py"
    "src/generators/comparison_hub_generator.py"
)

for file in "${files_to_remove[@]}"; do
    if [ -f "$file" ]; then
        rm -f "$file"
        echo "   ✓ Removed: $file"
    else
        echo "   ⊘ Not found: $file"
    fi
done

echo ""

# ============================================================================
# 2. REMOVE BUILD ARTIFACTS
# ============================================================================
echo "🗑️  Step 2: Removing build artifacts..."

# Remove egg-info directories
if [ -d "contributions_insights_toolkit.egg-info" ]; then
    rm -rf "contributions_insights_toolkit.egg-info"
    echo "   ✓ Removed: contributions_insights_toolkit.egg-info/"
fi

if [ -d "pr_analysis_toolkit.egg-info" ]; then
    rm -rf "pr_analysis_toolkit.egg-info"
    echo "   ✓ Removed: pr_analysis_toolkit.egg-info/"
fi

# Remove build directories
for dir in "build" "dist" ".eggs"; do
    if [ -d "$dir" ]; then
        rm -rf "$dir"
        echo "   ✓ Removed: $dir/"
    fi
done

# Remove Python cache
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true

echo "   ✓ Removed: Python cache files"
echo ""

# ============================================================================
# 3. REMOVE OLD DATA FOLDERS
# ============================================================================
echo "🗑️  Step 3: Checking for old data folders..."

if [ -d "data/pavanduo_OLD_1216_comments" ]; then
    rm -rf "data/pavanduo_OLD_1216_comments"
    echo "   ✓ Removed: data/pavanduo_OLD_1216_comments/"
else
    echo "   ⊘ No old data folders found"
fi

echo ""

# ============================================================================
# 4. VERIFY GITIGNORE
# ============================================================================
echo "📋 Step 4: Verifying .gitignore..."

if [ ! -f ".gitignore" ]; then
    echo "   ❌ ERROR: .gitignore file not found!"
    echo "   Please create .gitignore before sharing."
    exit 1
else
    echo "   ✓ .gitignore exists"
fi

echo ""

# ============================================================================
# 5. CHECK FOR SENSITIVE DATA
# ============================================================================
echo "🔍 Step 5: Checking for sensitive data..."

# Check for hardcoded paths
hardcoded=$(grep -r "/Users/pavan" src/ 2>/dev/null | wc -l | tr -d ' ')
if [ "$hardcoded" -gt 0 ]; then
    echo "   ⚠️  WARNING: Found $hardcoded instance(s) of hardcoded paths in src/"
    echo "   Run: grep -r '/Users/pavan' src/"
else
    echo "   ✓ No hardcoded paths found"
fi

# Check for tokens
tokens=$(grep -r "ghp_\|Bearer " . 2>/dev/null | grep -v ".git" | wc -l | tr -d ' ')
if [ "$tokens" -gt 0 ]; then
    echo "   ⚠️  WARNING: Possible tokens found in files"
else
    echo "   ✓ No obvious tokens found"
fi

# Check for sensitive files
sensitive_files=(".env" "tokens.json" "secrets.yaml" "credentials.json")
found_sensitive=false
for file in "${sensitive_files[@]}"; do
    if [ -f "$file" ]; then
        echo "   ⚠️  WARNING: Sensitive file exists: $file"
        found_sensitive=true
    fi
done

if [ "$found_sensitive" = false ]; then
    echo "   ✓ No sensitive files found"
fi

echo ""

# ============================================================================
# 6. VERIFY DATA FOLDERS ARE IGNORED
# ============================================================================
echo "📋 Step 6: Verifying data folders will be ignored..."

if [ -d ".git" ]; then
    # Check git status (won't show if properly ignored)
    data_in_git=$(git status --porcelain | grep "data/" | wc -l | tr -d ' ')
    output_in_git=$(git status --porcelain | grep "output/" | wc -l | tr -d ' ')
    
    if [ "$data_in_git" -gt 0 ]; then
        echo "   ⚠️  WARNING: data/ folder appears in git status"
    else
        echo "   ✓ data/ folder is properly ignored"
    fi
    
    if [ "$output_in_git" -gt 0 ]; then
        echo "   ⚠️  WARNING: output/ folder appears in git status"
    else
        echo "   ✓ output/ folder is properly ignored"
    fi
else
    echo "   ⊘ Not a git repository (skipping git checks)"
fi

echo ""

# ============================================================================
# 7. SUMMARY
# ============================================================================
echo "╔════════════════════════════════════════════════════════════════════════╗"
echo "║     ✅ CLEANUP COMPLETE                                               ║"
echo "╚════════════════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Summary:"
echo "   ✓ Backup files removed"
echo "   ✓ Build artifacts cleaned"
echo "   ✓ Python cache cleaned"
echo "   ✓ .gitignore verified"
echo ""
echo "⚠️  IMPORTANT REMINDERS:"
echo "   1. data/ folder (14.8 MB) will NOT be shared (in .gitignore)"
echo "   2. output/ folder will NOT be shared (in .gitignore)"
echo "   3. Run 'git status' to verify only source code is tracked"
echo "   4. Test installation in clean environment before sharing"
echo ""
echo "🚀 Ready to share! You can now:"
echo "   - Commit and push to Git"
echo "   - Create a zip file of the directory"
echo "   - Share documentation with colleagues"
echo ""
echo "📖 See SHARING_GUIDE.md for complete instructions"
echo ""

