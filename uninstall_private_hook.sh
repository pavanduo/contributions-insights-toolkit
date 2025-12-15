#!/bin/bash
# Private Pre-Commit Hook Uninstaller
# Safely removes ONLY the hook and checklist we installed

set -e

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🗑️  Uninstalling Private Pre-Commit Hook"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Configuration (can be overridden by environment variables)
TARGET_REPO="${TARGET_REPO}"  # Optional: defaults to current directory
if [ -z "$TARGET_REPO" ]; then
    # Auto-detect: look for .git in current directory or common locations
    if [ -d ".git" ]; then
        TARGET_REPO="$(pwd)"
    else
        echo "⚠️  TARGET_REPO not set, will search for hooks in common locations"
    fi
fi

HOOK_FILE="${TARGET_REPO}/.git/hooks/pre-commit"
CHECKLIST_DIR="$HOME/duolingo-checklists"
BACKUP_DIR="$HOME/.duolingo-hook-backups"

# Check what exists
HOOK_EXISTS=false
CHECKLIST_EXISTS=false

if [ -f "$HOOK_FILE" ]; then
    HOOK_EXISTS=true
fi

if [ -f "$CHECKLIST_FILE" ]; then
    CHECKLIST_EXISTS=true
fi

if [ "$HOOK_EXISTS" = false ] && [ "$CHECKLIST_EXISTS" = false ]; then
    echo "ℹ️  Nothing to uninstall - hook and checklist not found."
    echo ""
    exit 0
fi

echo "Found installed components:"
echo ""

# Show what will be removed
if [ "$HOOK_EXISTS" = true ]; then
    # Verify it's OUR hook before deleting (check for our checklist pattern)
    if grep -q "duolingo-checklists/.*_precommit_checklist.md" "$HOOK_FILE" 2>/dev/null; then
        echo "  ✅ Pre-commit hook: $HOOK_FILE"
        CONFIRMED_OUR_HOOK=true
    else
        echo "  ⚠️  Pre-commit hook exists but doesn't look like ours"
        echo "     Location: $HOOK_FILE"
        echo "     (Will NOT delete - might be different hook)"
        CONFIRMED_OUR_HOOK=false
    fi
fi

if [ "$CHECKLIST_EXISTS" = true ]; then
    echo "  ✅ Checklist: $CHECKLIST_FILE"
fi

echo ""
read -p "Proceed with uninstall? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Uninstall cancelled."
    echo ""
    exit 0
fi

echo ""
echo "Uninstalling..."
echo ""

# Create backup before removing
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
mkdir -p "$BACKUP_DIR"

# Remove hook (only if it's ours)
if [ "$HOOK_EXISTS" = true ] && [ "$CONFIRMED_OUR_HOOK" = true ]; then
    echo "📦 Backing up hook to: $BACKUP_DIR/pre-commit.$TIMESTAMP"
    cp "$HOOK_FILE" "$BACKUP_DIR/pre-commit.$TIMESTAMP"
    
    echo "🗑️  Removing hook: $HOOK_FILE"
    rm "$HOOK_FILE"
    echo "   ✅ Hook removed"
else
    if [ "$HOOK_EXISTS" = true ]; then
        echo "⏭️  Skipping hook removal (not our hook)"
    fi
fi

# Remove checklist
if [ "$CHECKLIST_EXISTS" = true ]; then
    CHECKLIST_BASENAME=$(basename "$CHECKLIST_FILE")
    echo "📦 Backing up checklist to: $BACKUP_DIR/${CHECKLIST_BASENAME%.md}.$TIMESTAMP.md"
    cp "$CHECKLIST_FILE" "$BACKUP_DIR/${CHECKLIST_BASENAME%.md}.$TIMESTAMP.md"
    
    echo "🗑️  Removing checklist: $CHECKLIST_FILE"
    rm "$CHECKLIST_FILE"
    echo "   ✅ Checklist removed"
    
    # Remove directory if empty
    if [ -d "$CHECKLIST_DIR" ] && [ -z "$(ls -A $CHECKLIST_DIR)" ]; then
        echo "🗑️  Removing empty directory: $CHECKLIST_DIR"
        rmdir "$CHECKLIST_DIR"
        echo "   ✅ Directory removed"
    fi
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ UNINSTALL COMPLETE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📦 Backups saved to: $BACKUP_DIR/"
echo ""
echo "To restore later:"
echo "  cp $BACKUP_DIR/pre-commit.$TIMESTAMP $HOOK_FILE"
if [ -n "$CHECKLIST_BASENAME" ]; then
    echo "  cp $BACKUP_DIR/${CHECKLIST_BASENAME%.md}.$TIMESTAMP.md $CHECKLIST_FILE"
fi
echo "  chmod +x $HOOK_FILE"
echo ""
echo "To reinstall fresh:"
echo "  ./install_private_hook.sh"
echo ""

