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
  echo ERROR: Local changes or untracked files detected. Nothing was changed.
  git status --short --branch
  echo Commit, relocate, or resolve local changes before pulling.
  exit /b 1
)
echo === LABORATORY: SAFE PULL (HTTP/1.1) ===
git -c http.version=HTTP/1.1 fetch origin main
if errorlevel 1 (
  echo ERROR: Fetch failed.
  exit /b 1
)
git merge --ff-only origin/main
if errorlevel 1 (
  echo ERROR: Fast-forward not possible. No rebase or stash was performed.
  git status --short --branch
  exit /b 1
)
git status --short --branch
echo SAFE PULL COMPLETE.
exit /b 0
