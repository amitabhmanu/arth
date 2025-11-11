# Pre-Commit Checklist

Before committing and pushing to Git, verify the following:

## Security Checks

- [ ] No `.env` files are tracked (check with `git status`)
- [ ] No API keys or secrets in code files
- [ ] No hardcoded database passwords
- [ ] No production credentials in configuration files
- [ ] JWT secret key is not the default in production

## File Checks

- [ ] Virtual environment (`venv/`, `.venv/`) is not tracked
- [ ] `node_modules/` is not tracked
- [ ] `__pycache__/` directories are not tracked
- [ ] Test results and coverage reports are not tracked
- [ ] Build outputs (`dist/`, `build/`) are not tracked
- [ ] IDE files (`.vscode/`, `.idea/`) are not tracked (unless team-shared)

## Code Quality

- [ ] No debug code or console.logs in production code
- [ ] No commented-out code blocks
- [ ] No TODO comments without issue tracking
- [ ] Code follows project style guidelines

## Documentation

- [ ] README.md is up to date
- [ ] API documentation is current
- [ ] Setup instructions are accurate
- [ ] Environment variable examples are provided

## Testing

- [ ] All tests pass locally
- [ ] No broken imports or missing dependencies
- [ ] TypeScript compiles without errors
- [ ] Python code has no syntax errors

## Database

- [ ] Migration files are included
- [ ] No database dumps or backups committed
- [ ] Database schema changes are documented

## Quick Verification Commands

```bash
# Check what will be committed
git status

# Verify .env is ignored
git check-ignore backend/.env frontend/.env

# Check for sensitive files
git ls-files | grep -E "\.env$|secret|password|key"

# Verify ignored files
git status --ignored | grep -E "\.env|node_modules|venv|__pycache__"
```

## Before First Push

1. Review all files with `git status`
2. Check for any large files (> 100MB)
3. Verify no personal information is included
4. Ensure `.gitignore` is working correctly
5. Create `.env.example` files if needed

## Common Issues

**Issue:** `.env` file is tracked
**Solution:** 
```bash
git rm --cached backend/.env
git commit -m "Remove .env from tracking"
```

**Issue:** Large files committed
**Solution:**
```bash
git rm --cached <large-file>
echo "<large-file>" >> .gitignore
git commit -m "Remove large file and add to .gitignore"
```

**Issue:** Accidental commit of sensitive data
**Solution:**
1. Remove from tracking: `git rm --cached <file>`
2. Add to `.gitignore`
3. Commit the removal
4. If already pushed, consider using `git filter-branch` or BFG Repo-Cleaner
5. **Rotate any exposed credentials immediately**
