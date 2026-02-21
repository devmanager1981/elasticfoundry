#!/bin/bash
# Git Cleanup Script - Remove unwanted files from git tracking

echo "🧹 Starting Git Cleanup..."
echo ""

# Remove folders
echo "📁 Removing folders from git..."
git rm -r --cached .kiro/ 2>/dev/null
git rm -r --cached .hypothesis/ 2>/dev/null

# Remove scratch/test files
echo "🗑️  Removing scratch and test files..."
git rm --cached client_connection.py 2>/dev/null
git rm --cached register_tool.py 2>/dev/null
git rm --cached test_index_name_fix.py 2>/dev/null
git rm --cached r1 2>/dev/null
git rm --cached r12.py 2>/dev/null
git rm --cached outputr12.txt 2>/dev/null

# Remove feedback and notes
echo "📝 Removing internal notes and feedback files..."
git rm --cached feed1.txt 2>/dev/null
git rm --cached feed2.txt 2>/dev/null
git rm --cached uifeedback.txt 2>/dev/null
git rm --cached uifeed3.txt 2>/dev/null
git rm --cached hackathonrules.txt 2>/dev/null
git rm --cached ideadetails.txt 2>/dev/null
git rm --cached Technical.txt 2>/dev/null
git rm --cached admin.html 2>/dev/null

# Remove documentation drafts
echo "📄 Removing documentation drafts..."
git rm --cached DEMO_SCRIPT.md 2>/dev/null
git rm --cached GIT_CLEANUP.md 2>/dev/null
git rm --cached SUBMISSION_CHECKLIST.md 2>/dev/null
git rm --cached TESTING_GUIDE.md 2>/dev/null
git rm --cached INDUSTRY_TEMPLATES_COMPLETE.md 2>/dev/null
git rm --cached UI_COMPACT_REDESIGN.md 2>/dev/null
git rm --cached UI_VIBRANT_REDESIGN.md 2>/dev/null
git rm --cached INDEX_NAME_FIX_SUMMARY.md 2>/dev/null
git rm --cached HORIZONTAL_PHASES_UPDATE.md 2>/dev/null
git rm --cached PRODUCTION_ENHANCEMENTS_SUMMARY.md 2>/dev/null
git rm --cached UI_IMPROVEMENTS_SUMMARY.md 2>/dev/null
git rm --cached UI_VIBRANT_REDESIGN_SUMMARY.md 2>/dev/null
git rm --cached BEFORE_AFTER_UI.md 2>/dev/null
git rm --cached STATUS_AND_FIXES.md 2>/dev/null
git rm --cached AGENT_TESTING_ISSUE.md 2>/dev/null
git rm --cached DEPLOYMENT_CHECKLIST.md 2>/dev/null

# Remove node_modules if accidentally added
echo "📦 Removing node_modules..."
git rm -r --cached node_modules/ 2>/dev/null
git rm -r --cached ui/node_modules/ 2>/dev/null
git rm --cached yarn.lock 2>/dev/null
git rm --cached package-lock.json 2>/dev/null

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "📊 Current git status:"
git status

echo ""
echo "🎯 Next steps:"
echo "1. Review the changes above"
echo "2. Commit: git commit -m 'Clean up repository - remove internal files'"
echo "3. Push: git push origin main"
