@echo off
rem Opens Antigravity in this folder and asks what kind of reel you want. It asks before running commands.
cd /d "%~dp0"
agy --mode accept-edits -i "I want a new reel. Ask me what kind, which song or story, and which look."
pause
