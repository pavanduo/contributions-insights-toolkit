#!/bin/bash
# Pre-commit hook for duolingo-android
# Reminds engineer to check against code review patterns

CHECKLIST_FILE="ANDROID_PRECOMMIT_CHECKLIST.md"

if [ -f "$CHECKLIST_FILE" ]; then
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "📋 PRE-COMMIT CHECKLIST REMINDER"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Please review the checklist before pushing:"
    echo "  $CHECKLIST_FILE"
    echo ""
    echo "Common review patterns:"
    grep "^## " "$CHECKLIST_FILE" | sed 's/^## /  ✓ /'
    echo ""
    read -p "Have you checked relevant items? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Commit cancelled. Please review the checklist."
        exit 1
    fi
fi

exit 0
