# Git Cleanup Guide

## Problem
If you previously ran `git add .` and npm files (node_modules) were added, you need to remove them from git tracking.

## Solution

### Step 1: Remove node_modules from git tracking (if already added)
```bash
git rm -r --cached node_modules
git rm -r --cached ui/node_modules
git rm --cached yarn.lock
git rm --cached package-lock.json
```

### Step 2: Verify .gitignore is working
```bash
git status
```
You should NOT see:
- node_modules/
- ui/node_modules/
- yarn.lock
- package-lock.json

### Step 3: Commit the cleanup
```bash
git add .gitignore LICENSE
git commit -m "Add LICENSE and fix .gitignore to exclude node_modules"
```

### Step 4: Verify what will be committed
```bash
git status
```

Should show only:
- Python files (foundry/, api/, tests/)
- React source files (ui/src/, ui/public/)
- Configuration files (requirements.txt, package.json, tsconfig.json)
- Documentation (README.md, DEMO_SCRIPT.md, etc.)
- Sample data (data/samples/)

Should NOT show:
- node_modules/ (thousands of files)
- .env (credentials)
- .venv/ (Python environment)
- __pycache__/

### Step 5: Push to GitHub
```bash
git push origin main
```

## Quick Check
Run this to see what would be committed:
```bash
git add .
git status
```

If you see node_modules or thousands of files, run Step 1 again.

## Alternative: Start Fresh (if git is messy)
```bash
# Remove git history
rm -rf .git

# Start fresh
git init
git add .
git status  # Verify node_modules is NOT listed
git commit -m "Initial commit - Elastic Agent Foundry"
git remote add origin [your-github-repo-url]
git push -u origin main
```
