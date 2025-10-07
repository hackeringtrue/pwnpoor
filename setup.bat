@echo off
echo ========================================
echo PWN Binary Analyzer - Setup Script
echo ========================================
echo.

echo [*] Checking Python installation...
python --version
if errorlevel 1 (
    echo [!] Python not found! Please install Python 3.7+ first.
    echo     Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo.

echo [*] Upgrading pip...
python -m pip install --upgrade pip
echo.

echo [*] Installing dependencies...
echo     This may take a few minutes...
echo.

pip install pwntools
if errorlevel 1 (
    echo [!] Failed to install pwntools
    echo     Try: python -m pip install pwntools
)

pip install capstone
if errorlevel 1 (
    echo [!] Failed to install capstone
)

pip install pyelftools
if errorlevel 1 (
    echo [!] Failed to install pyelftools
)

pip install rich
if errorlevel 1 (
    echo [!] Failed to install rich
)

echo.
echo [*] Verifying installation...
python -c "import pwn; print('[+] pwntools installed')" 2>nul || echo [-] pwntools not installed
python -c "import capstone; print('[+] capstone installed')" 2>nul || echo [-] capstone not installed
python -c "import elftools; print('[+] pyelftools installed')" 2>nul || echo [-] pyelftools not installed
python -c "import rich; print('[+] rich installed')" 2>nul || echo [-] rich not installed

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Get a binary file to analyze (e.g., from CTF challenges)
echo   2. Run: python pwn_analyzer.py binary_file
echo   3. Check README.md for more usage examples
echo.
echo For Linux/WSL users:
echo   Use WSL for full pwntools functionality
echo   Run: wsl
echo        cd /mnt/c/Users/phone/.android/pwn.tools
echo        pip3 install -r requirements.txt
echo        python3 pwn_analyzer.py binary_file
echo.
pause
