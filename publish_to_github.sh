#!/bin/bash

# Publish to GitHub Helper Script
# This script helps publish the Ista integration to GitHub

echo "🚀 Publishing Ista Energy Monitor to GitHub"
echo "=============================================="
echo ""

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
    echo "✓ Git initialized"
    echo ""
fi

# Check if there are uncommitted changes
if ! git diff-index --quiet HEAD -- 2>/dev/null; then
    echo "📝 Uncommitted changes detected"
    echo ""
    echo "Files to commit:"
    git status --short
    echo ""
    read -p "Commit these changes? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git add .
        read -p "Commit message: " commit_msg
        git commit -m "$commit_msg"
        echo "✓ Changes committed"
    fi
    echo ""
fi

# Check if remote exists
if ! git remote | grep -q "origin"; then
    echo "🔗 Adding GitHub remote..."
    git remote add origin https://github.com/sircuri/ista-plugin.git
    echo "✓ Remote added: https://github.com/sircuri/ista-plugin.git"
    echo ""
fi

# Check current branch
current_branch=$(git branch --show-current)
if [ "$current_branch" != "main" ]; then
    echo "📌 Renaming branch to 'main'..."
    git branch -M main
    echo "✓ Branch renamed to 'main'"
    echo ""
fi

echo "📤 Ready to push to GitHub!"
echo ""
echo "⚠️  IMPORTANT: Before pushing, make sure you have:"
echo "   1. Created a PUBLIC repository at: https://github.com/new"
echo "   2. Repository name: ista-plugin"
echo "   3. Do NOT initialize with README, .gitignore, or license"
echo ""
read -p "Have you created the GitHub repository? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Please create the repository first, then run this script again"
    echo "   Go to: https://github.com/new"
    exit 1
fi

echo ""
echo "🚀 Pushing to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Successfully pushed to GitHub!"
    echo ""
    echo "📋 Next steps:"
    echo ""
    echo "1. Create a release tag:"
    echo "   git tag -a v1.0.0 -m 'Initial release v1.0.0'"
    echo "   git push origin v1.0.0"
    echo ""
    echo "2. Create a GitHub release:"
    echo "   Visit: https://github.com/sircuri/ista-plugin/releases/new"
    echo "   Select tag: v1.0.0"
    echo "   Title: v1.0.0 - Initial Release"
    echo "   Add release notes from CHANGELOG.md"
    echo ""
    echo "3. Install via HACS:"
    echo "   HACS → Integrations → ⋮ → Custom repositories"
    echo "   Add: https://github.com/sircuri/ista-plugin"
    echo "   Category: Integration"
    echo ""
    echo "🎉 Your integration is now public and HACS-ready!"
else
    echo ""
    echo "❌ Push failed. Common issues:"
    echo "   - Repository doesn't exist on GitHub"
    echo "   - Authentication failed (check your credentials)"
    echo "   - Remote URL is incorrect"
    echo ""
    echo "To fix:"
    echo "   1. Verify repository exists: https://github.com/sircuri/ista-plugin"
    echo "   2. Check remote URL: git remote -v"
    echo "   3. Try again with: git push -u origin main"
fi
