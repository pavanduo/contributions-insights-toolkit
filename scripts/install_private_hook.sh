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

# Configuration (must be set by user or toolkit)
TARGET_REPO="${TARGET_REPO}"  # Must be set by user or toolkit
CHECKLIST_DIR="$HOME/duolingo-checklists"
USERNAME="${USERNAME}"  # Must be set by user or toolkit
CHECKLIST_FILE="${USERNAME}_precommit_checklist.md"

# Validate USERNAME is set
if [ -z "$USERNAME" ]; then
    echo "❌ Error: USERNAME not set"
    echo ""
    echo "Usage:"
    echo "  TARGET_REPO=/path/to/repo USERNAME=your_github_username ./install_private_hook.sh"
    echo ""
    echo "Or use the toolkit command:"
    echo "  toolkit checklist your_github_username --auto-install"
    exit 1
fi

# Validate TARGET_REPO is set
if [ -z "$TARGET_REPO" ]; then
    echo "❌ Error: TARGET_REPO not set"
    echo ""
    echo "Usage:"
    echo "  TARGET_REPO=/path/to/repo USERNAME=$USERNAME ./install_private_hook.sh"
    echo ""
    echo "Example:"
    echo "  TARGET_REPO=~/code/my-project USERNAME=myusername ./install_private_hook.sh"
    exit 1
fi

# Verify target repo exists
if [ ! -d "$TARGET_REPO/.git" ]; then
    echo "❌ Error: Target repo not found at $TARGET_REPO"
    echo ""
    echo "Make sure the path is correct and points to a Git repository."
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

# Check for existing hook and auto-merge if needed
EXISTING_HOOK_CONTENT=""
if [ -f "$TARGET_REPO/.git/hooks/pre-commit" ]; then
    echo ""
    echo "ℹ️  Existing pre-commit hook detected"
    
    # Backup existing hook
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_DIR="$HOME/.duolingo-hook-backups"
    mkdir -p "$BACKUP_DIR"
    cp "$TARGET_REPO/.git/hooks/pre-commit" "$BACKUP_DIR/pre-commit.existing.$TIMESTAMP"
    echo "📦 Backed up to: $BACKUP_DIR/pre-commit.existing.$TIMESTAMP"
    
    # Check if it's a pre-commit framework hook
    if grep -q "pre-commit.com" "$TARGET_REPO/.git/hooks/pre-commit"; then
        echo "✅ Detected: pre-commit framework"
        echo "🔧 Will merge: Personal checklist + Project hooks"
        EXISTING_HOOK_CONTENT=$(cat "$TARGET_REPO/.git/hooks/pre-commit")
    else
        echo "⚠️  Unknown hook type - will merge anyway"
        EXISTING_HOOK_CONTENT=$(cat "$TARGET_REPO/.git/hooks/pre-commit")
    fi
    echo ""
fi

# Create pre-commit hook (merged if existing hook found)
echo "🪝 Installing pre-commit hook..."

if [ -n "$EXISTING_HOOK_CONTENT" ]; then
    # Create merged hook that runs BOTH personal checklist AND existing project hooks
    cat > "$TARGET_REPO/.git/hooks/pre-commit" << 'HOOK'
#!/bin/bash
# MERGED PRE-COMMIT HOOK
# Part 1: Personal checklist (optional, can be skipped)
# Part 2: Project hooks (required, always runs)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PART 1: Personal Pre-Commit Checklist
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CHECKLIST="$HOME/duolingo-checklists/USERNAME_PLACEHOLDER_precommit_checklist.md"

# Only show checklist if it exists
if [ -f "$CHECKLIST" ]; then
    # Get staged files
    STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)

    # Only proceed if files are staged
    if [ -n "$STAGED_FILES" ]; then
        # Smart detection: Only show relevant sections
        show_section() {
            local section="$1"
            # Use awk instead of sed for better special character handling
            if grep -qF "## $section" "$CHECKLIST"; then
                echo ""
                echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
                awk -v section="$section" '
                    $0 ~ "^## " section {flag=1; print; next}
                    /^## / && flag {exit}
                    flag {print}
                ' "$CHECKLIST"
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
            
            # Check if running interactively
            if [ -t 0 ]; then
                # Interactive mode: prompt user
                read -p "Did you review the relevant items above? (y/n) " -n 1 -r
                echo ""
                if [[ ! $REPLY =~ ^[Yy]$ ]]; then
                    echo ""
                    echo "❌ Commit aborted. Please review the checklist and try again."
                    echo ""
                    exit 1
                fi
                echo ""
                echo "✅ Checklist reviewed. Proceeding with project hooks..."
                echo ""
            else
                # Non-interactive mode (IDE/GUI): just show checklist, don't block
                echo "⚠️  Running in non-interactive mode (IDE/GUI detected)"
                echo "📋 Please review the checklist above before committing."
                echo "✅ Proceeding with project hooks..."
                echo ""
            fi
        fi
    fi
fi

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PART 2: Existing Project Hooks (REQUIRED - ALWAYS RUNS)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

EXISTING_HOOK_START_MARKER
HOOK

    # Append the existing hook content after the marker
    sed -i.bak '/EXISTING_HOOK_START_MARKER/r /dev/stdin' "$TARGET_REPO/.git/hooks/pre-commit" <<< "$EXISTING_HOOK_CONTENT"
    
    # Remove the marker line
    sed -i.bak2 '/EXISTING_HOOK_START_MARKER/d' "$TARGET_REPO/.git/hooks/pre-commit"
    
    # Replace placeholder with actual username
    sed -i.bak3 "s/USERNAME_PLACEHOLDER/$USERNAME/g" "$TARGET_REPO/.git/hooks/pre-commit"
    
    # Clean up backup files
    rm -f "$TARGET_REPO/.git/hooks/pre-commit.bak" "$TARGET_REPO/.git/hooks/pre-commit.bak2" "$TARGET_REPO/.git/hooks/pre-commit.bak3"
    
    chmod +x "$TARGET_REPO/.git/hooks/pre-commit"
    
    echo "✅ Merged hook installed (personal checklist + existing project hooks)"
    echo "✅ Hook location: $TARGET_REPO/.git/hooks/pre-commit"
else
    # No existing hook - install standalone personal checklist hook
    cat > "$TARGET_REPO/.git/hooks/pre-commit" << 'HOOK'
#!/bin/bash
# Personal Pre-Commit Checklist Hook

CHECKLIST="$HOME/duolingo-checklists/USERNAME_PLACEHOLDER_precommit_checklist.md"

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
    if grep -qF "## $section" "$CHECKLIST"; then
        echo ""
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        awk -v section="$section" '
            $0 ~ "^## " section {flag=1; print; next}
            /^## / && flag {exit}
            flag {print}
        ' "$CHECKLIST"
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
    
    if [ -t 0 ]; then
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
    else
        echo "⚠️  Running in non-interactive mode (IDE/GUI detected)"
        echo "📋 Please review the checklist above before committing."
        echo "✅ Proceeding with commit..."
        echo ""
    fi
fi

exit 0
HOOK
    
    # Replace placeholder with actual username
    sed -i.bak "s/USERNAME_PLACEHOLDER/$USERNAME/g" "$TARGET_REPO/.git/hooks/pre-commit"
    rm "$TARGET_REPO/.git/hooks/pre-commit.bak"
    
    chmod +x "$TARGET_REPO/.git/hooks/pre-commit"
    
    echo "✅ Personal checklist hook installed (no existing hooks found)"
    echo "✅ Hook location: $TARGET_REPO/.git/hooks/pre-commit"
fi
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ INSTALLATION COMPLETE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📍 Your checklist: $CHECKLIST_DIR/$CHECKLIST_FILE"
echo "🪝 Hook location: $TARGET_REPO/.git/hooks/pre-commit"
echo ""
if [ -n "$EXISTING_HOOK_CONTENT" ]; then
    echo "🔗 HOOK EXECUTION ORDER:"
    echo "   1️⃣  Your personal checklist (optional, can skip)"
    echo "   2️⃣  Existing project hooks (required, always runs)"
    echo "   ✅ All existing pre-commit checks are preserved!"
    echo ""
fi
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
echo "   ✅ Interactive confirmation before running project hooks"
echo "   ✅ Silent when no relevant changes detected"
echo ""
echo "💡 TIP: To temporarily bypass (emergencies only):"
echo "   git commit --no-verify -m 'message'"
echo ""
echo "📝 To update checklist later:"
echo "   cp output/$CHECKLIST_FILE $CHECKLIST_DIR/"
echo ""

