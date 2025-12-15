#!/bin/bash
# Update Script - Simplest way to update your checklist
# Two modes: checklist-only OR full reinstall

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔄 Update Personal Pre-Commit Checklist"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Configuration
CHECKLIST_DIR="$HOME/duolingo-checklists"
USERNAME="${USERNAME}"  # Must be set by user or toolkit
CHECKLIST_FILE="${USERNAME}_precommit_checklist.md"

# Validate USERNAME is set
if [ -z "$USERNAME" ]; then
    echo "❌ Error: USERNAME not set"
    echo ""
    echo "Usage:"
    echo "  USERNAME=your_github_username ./update_checklist.sh"
    echo ""
    echo "Or use the toolkit command:"
    echo "  toolkit checklist your_github_username"
    echo "  ./update_checklist.sh  # USERNAME will be auto-detected"
    exit 1
fi

# Check if checklist exists in output
if [ ! -f "output/$CHECKLIST_FILE" ]; then
    echo "❌ Error: No checklist found at output/$CHECKLIST_FILE"
    echo ""
    echo "Did you regenerate your checklist?"
    echo "  toolkit checklist $USERNAME"
    exit 1
fi

# Check if installed
if [ ! -f "$CHECKLIST_DIR/$CHECKLIST_FILE" ]; then
    echo "❌ Error: No installed checklist found at $CHECKLIST_DIR/$CHECKLIST_FILE"
    echo ""
    echo "Hook not installed yet?"
    echo "  ./install_private_hook.sh"
    exit 1
fi

echo "📋 Found new checklist: output/$CHECKLIST_FILE"
echo "📍 Current checklist: $CHECKLIST_DIR/$CHECKLIST_FILE"
echo ""

# Show what changed
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 CHANGES:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Count differences
OLD_LINES=$(wc -l < "$CHECKLIST_DIR/$CHECKLIST_FILE" | tr -d ' ')
NEW_LINES=$(wc -l < "output/$CHECKLIST_FILE" | tr -d ' ')
OLD_SECTIONS=$(grep -c "^## " "$CHECKLIST_DIR/$CHECKLIST_FILE" || echo 0)
NEW_SECTIONS=$(grep -c "^## " "output/$CHECKLIST_FILE" || echo 0)

echo ""
echo "  Lines:    $OLD_LINES → $NEW_LINES"
echo "  Sections: $OLD_SECTIONS → $NEW_SECTIONS"
echo ""

# Check for new categories
NEW_CATEGORIES=$(comm -13 \
    <(grep "^## " "$CHECKLIST_DIR/$CHECKLIST_FILE" | sort) \
    <(grep "^## " "output/$CHECKLIST_FILE" | sort) \
    2>/dev/null || true)

if [ -n "$NEW_CATEGORIES" ]; then
    echo "  🆕 New categories:"
    echo "$NEW_CATEGORIES" | sed 's/^/     /'
    echo ""
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

read -p "Update checklist? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Update cancelled."
    exit 0
fi

# Backup old checklist
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="$HOME/.duolingo-hook-backups"
mkdir -p "$BACKUP_DIR"

echo ""
echo "📦 Backing up current checklist to: $BACKUP_DIR/${CHECKLIST_FILE}.${TIMESTAMP}"
cp "$CHECKLIST_DIR/$CHECKLIST_FILE" "$BACKUP_DIR/${CHECKLIST_FILE}.${TIMESTAMP}"

# Update checklist
echo "🔄 Updating checklist..."
cp "output/$CHECKLIST_FILE" "$CHECKLIST_DIR/$CHECKLIST_FILE"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ UPDATE COMPLETE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "✨ Your checklist is now up-to-date!"
echo ""
echo "📍 Location: $CHECKLIST_DIR/$CHECKLIST_FILE"
echo "🪝 Hook: Will use new checklist on next commit"
echo ""
echo "ℹ️  NOTE: The hook reads the checklist file at runtime,"
echo "   so no hook reinstall needed - it's already active!"
echo ""
echo "To rollback:"
echo "  cp $BACKUP_DIR/${CHECKLIST_FILE}.${TIMESTAMP} $CHECKLIST_DIR/$CHECKLIST_FILE"
echo ""

