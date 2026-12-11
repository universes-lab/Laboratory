@echo off
rem Historical entry point. Safe update only; never auto-stash, rebase or push.
call "%~dp0pull_Laboratory.bat"
exit /b %errorlevel%
