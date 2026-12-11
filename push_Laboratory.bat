@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
if errorlevel 1 (
  echo ERROR: Cannot open repository directory.
  exit /b 1
)
git rev-parse --is-inside-work-tree >nul 2>&1
if errorlevel 1 (
  echo ERROR: Not a Git repository.
  exit /b 1
)
set "BRANCH="
for /f "delims=" %%B in ('git branch --show-current') do set "BRANCH=%%B"
if /I not "%BRANCH%"=="main" (
  echo ERROR: Expected branch main. Current: %BRANCH%
  exit /b 1
)
set "DIRTY="
for /f "delims=" %%L in ('git status --porcelain --untracked-files=normal') do set "DIRTY=1"
if defined DIRTY (
  echo ERROR: Uncommitted or untracked files are not included in a push.
  git status --short --branch
  echo Commit intended changes first. Nothing was pushed.
  exit /b 1
)
echo === LABORATORY: SAFE PUSH (HTTP/1.1) ===
git -c http.version=HTTP/1.1 fetch origin main
if errorlevel 1 (
  echo ERROR: Fetch failed. Push canceled.
  exit /b 1
)
git merge-base --is-ancestor origin/main HEAD
if errorlevel 1 (
  echo ERROR: Local main is behind or diverged from origin/main.
  echo Pull and resolve the difference before pushing.
  git status --short --branch
  exit /b 1
)
git -c http.version=HTTP/1.1 push origin main
if errorlevel 1 (
  echo ERROR: Push failed. Local commits remain intact.
  exit /b 1
)
git status --short --branch
echo SAFE PUSH COMPLETE.
exit /b 0
