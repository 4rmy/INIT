@echo off
REM --- Step 1: Ensure PyInstaller is installed ---
python -m pip show pyinstaller >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo PyInstaller not found. Installing...
    python -m pip install pyinstaller
)

REM --- Step 2: Build the executable ---
echo Building main.exe from app.py...
pyinstaller --onefile --name main app.py

REM --- Step 3: Move executable to current folder ---
if exist dist\main.exe (
    move /Y dist\main.exe .
    echo Build successful: main.exe created in current folder.
) else (
    echo Build failed.
    pause
    exit /b 1
)

REM --- Step 4: Clean up build files ---
rmdir /S /Q build
rmdir /S /Q dist
if exist main.spec del main.spec

REM --- Step 5: Run the executable and keep console open ---
echo Running main.exe...
main.exe

echo Program finished. Press any key to exit.
pause
