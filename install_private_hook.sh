#!/bin/bash
# Private Pre-Commit Hook Installer
# This script installs YOUR personal checklist as a local git hook
# Completely invisible to others - no trace in remote repo

set -e

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔒 Installing Private Pre-Commit Hook"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Configuration
TARGET_REPO="$HOME/Workspace/Android/duolingo-android"
CHECKLIST_DIR="$HOME/duolingo-checklists"
CHECKLIST_FILE="pavanduo_precommit_checklist.md"

# Verify target repo exists
if [ ! -d "$TARGET_REPO/.git" ]; then
    echo "❌ Error: duolingo-android repo not found at $TARGET_REPO"
    exit 1
fi

# Create checklist directory
echo "📁 Creating private checklist directory..."
mkdir -p "$CHECKLIST_DIR"

# Copy checklist
echo "📋 Copying your personal checklist..."
if [ -f "output/$CHECKLIST_FILE" ]; then
    cp "output/$CHECKLIST_FILE" "$CHECKLIST_DIR/"
    echo "✅ Checklist copied to: $CHECKLIST_DIR/$CHECKLIST_FILE"
else
    echo "❌ Error: Checklist not found at output/$CHECKLIST_FILE"
    exit 1
fi

# Check for existing hook
if [ -f "$TARGET_REPO/.git/hooks/pre-commit" ]; then
    echo ""
    echo "⚠️  WARNING: A pre-commit hook already exists!"
    echo "   Location: $TARGET_REPO/.git/hooks/pre-commit"
    echo ""
    echo "   This will OVERWRITE the existing hook."
    echo ""
    read -p "Continue and overwrite? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Installation cancelled."
        echo ""
        echo "To merge both hooks, see: PRIVATE_HOOK_GUIDE.md"
        exit 0
    fi
    # Backup existing hook
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_DIR="$HOME/.duolingo-hook-backups"
    mkdir -p "$BACKUP_DIR"
    cp "$TARGET_REPO/.git/hooks/pre-commit" "$BACKUP_DIR/pre-commit.existing.$TIMESTAMP"
    echo "📦 Backed up existing hook to: $BACKUP_DIR/pre-commit.existing.$TIMESTAMP"
    echo ""
fi

# Create pre-commit hook
echo "🪝 Installing pre-commit hook..."
cat > "$TARGET_REPO/.git/hooks/pre-commit" << 'HOOK'
#!/bin/bash

CHECKLIST="$HOME/duolingo-checklists/pavanduo_precommit_checklist.md"

# Only run if checklist exists
if [ ! -f "$CHECKLIST" ]; then
    exit 0
fi

# Get staged files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)

# Skip if no files staged
if [ -z "$STAGED_FILES" ]; then
    exit 0
fi

# Smart detection: Only show relevant sections
show_section() {
    local section="$1"
    if grep -q "## $section" "$CHECKLIST"; then
        echo ""
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        sed -n "/## $section/,/^## /p" "$CHECKLIST" | sed '$d'
    fi
}

# Detect what's being changed
HAS_TESTS=$(echo "$STAGED_FILES" | grep -i "test")
HAS_EXPERIMENTS=$(git diff --cached | grep -iE "experiment|treatment|getConditionAndTreat|ExperimentsRepository")
HAS_RXJAVA=$(git diff --cached | grep -iE "flowable|observable|subscribe|\.rx\.|switchMap|flatMap")
HAS_UI=$(echo "$STAGED_FILES" | grep -E "\.xml$|compose|View\.kt|Fragment\.kt|Activity\.kt")
HAS_KOTLIN=$(echo "$STAGED_FILES" | grep "\.kt$")

# Show relevant sections only
SHOW_CHECKLIST=false

if [ -n "$HAS_EXPERIMENTS" ]; then
    show_section "Experiment Best Practices"
    SHOW_CHECKLIST=true
fi

if [ -n "$HAS_TESTS" ]; then
    show_section "Testing Principles"
    SHOW_CHECKLIST=true
fi

if [ -n "$HAS_RXJAVA" ]; then
    show_section "RxJava & Reactive Patterns"
    SHOW_CHECKLIST=true
fi

if [ -n "$HAS_UI" ]; then
    show_section "UI/UX & Android Best Practices"
    SHOW_CHECKLIST=true
fi

if [ -n "$HAS_KOTLIN" ] && [ -z "$HAS_TESTS" ]; then
    # Only show Kotlin section if not already showing tests
    show_section "Kotlin Idioms & Best Practices"
    SHOW_CHECKLIST=true
fi

if [ "$SHOW_CHECKLIST" = true ]; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "📋 PERSONAL PRE-COMMIT CHECKLIST"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Based on YOUR past code review patterns."
    echo ""
    read -p "Did you review the relevant items above? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo ""
        echo "❌ Commit aborted. Please review the checklist and try again."
        echo ""
        exit 1
    fi
    echo ""
    echo "✅ Checklist reviewed. Proceeding with commit..."
    echo ""
fi

exit 0
HOOK

chmod +x "$TARGET_REPO/.git/hooks/pre-commit"

echo "✅ Hook installed at: $TARGET_REPO/.git/hooks/pre-commit"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ INSTALLATION COMPLETE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📍 Your checklist: $CHECKLIST_DIR/$CHECKLIST_FILE"
echo "🪝 Hook location: $TARGET_REPO/.git/hooks/pre-commit"
echo ""
echo "🔒 PRIVACY GUARANTEED:"
echo "   ✅ Hook lives in .git/hooks/ (NEVER tracked by git)"
echo "   ✅ Checklist stored outside repo"
echo "   ✅ No .gitignore entry needed"
echo "   ✅ No trace in remote repository"
echo "   ✅ Nobody knows you're using it"
echo ""
echo "🎯 SMART FEATURES:"
echo "   ✅ Only shows sections relevant to your changes"
echo "   ✅ Detects: Experiments, Tests, RxJava, UI, Kotlin"
echo "   ✅ Interactive confirmation before commit"
echo "   ✅ Silent when no relevant changes detected"
echo ""
echo "💡 TIP: To temporarily bypass (emergencies only):"
echo "   git commit --no-verify -m 'message'"
echo ""
echo "📝 To update checklist later:"
echo "   cp output/$CHECKLIST_FILE $CHECKLIST_DIR/"
echo ""

