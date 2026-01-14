#!/bin/bash

# Quick commit script - stages all changes, prompts for message, and pushes

set -e

# Get current branch name
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)

echo "================================================"
echo "Quick Commit Script"
echo "================================================"
echo "Current branch: $CURRENT_BRANCH"
echo ""

# Show status
echo "Current changes:"
git status --short
echo ""

# Prompt for commit message
read -p "Enter commit message: " COMMIT_MESSAGE

if [ -z "$COMMIT_MESSAGE" ]; then
    echo "Error: Commit message cannot be empty"
    exit 1
fi

# Check if dry run
if [ "$1" = "--dry-run" ]; then
    echo ""
    echo "=== DRY RUN MODE ==="
    echo "Would execute:"
    echo "  1. git add -A"
    echo "  2. git commit -m \"$COMMIT_MESSAGE\""
    echo "  3. git push origin $CURRENT_BRANCH"
    echo ""
    echo "Files that would be staged:"
    git status --short
    exit 0
fi

# Stage all changes
echo ""
echo "Staging all changes..."
git add -A

# Commit
echo "Committing changes..."
git commit -m "$COMMIT_MESSAGE"

# Push to current branch
echo "Pushing to origin/$CURRENT_BRANCH..."
git push origin "$CURRENT_BRANCH"

echo ""
echo "✓ Successfully committed and pushed to $CURRENT_BRANCH"
