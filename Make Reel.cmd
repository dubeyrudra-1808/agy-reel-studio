@echo off
rem Opens Antigravity in this folder and starts a new reel. It asks before running commands.
cd /d "%~dp0"
agy --mode accept-edits -i "Make a video with the make-reel skill."
pause
