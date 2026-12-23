@echo off
rem Opens and saves every character once, after a part was added to or removed from Child Base.blend.
rem Runs at low priority on 3 processor threads.
cd /d "%~dp0"
echo Close the character files in Blender first.
pause
start "" /b /wait /belownormal "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background -t 3 --python-exit-code 1 --python refresh.py
if errorlevel 1 (echo Something went wrong. Read the lines above.) else (echo Done.)
pause
