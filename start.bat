@echo off
:: ─────────────────────────────────────────────────────
::  KEEP-ALIVE TRICK: When double-clicked, re-launch
::  inside "cmd /k" so the window NEVER auto-closes.
:: ─────────────────────────────────────────────────────
if "%~1"=="" (
    cmd /k "%~f0" run
    exit /b
)

setlocal enabledelayedexpansion
title Venom AI Assistant
color 0A
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo.
echo  ██╗   ██╗███████╗███╗   ██╗ ██████╗ ███╗   ███╗
echo  ██║   ██║██╔════╝████╗  ██║██╔═══██╗████╗ ████║
echo  ██║   ██║█████╗  ██╔██╗ ██║██║   ██║██╔████╔██║
echo  ╚██╗ ██╔╝██╔══╝  ██║╚██╗██║██║   ██║██║╚██╔╝██║
echo   ╚████╔╝ ███████╗██║ ╚████║╚██████╔╝██║ ╚═╝ ██║
echo    ╚═══╝  ╚══════╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝     ╚═╝
echo.
echo  ──────────────────────────────────────────────────
echo          Venom AI Assistant - By HunterIsLive
echo  ──────────────────────────────────────────────────
echo.

:: ═════════════════════════════════════════════════════
::  STEP 1: Find best Python (highest version)
:: ═════════════════════════════════════════════════════
echo  [1/5] Searching for Python...

set "PY="

:: -- Try py launcher with highest version first --
for %%V in (3.13 3.12 3.11 3.10) do (
    if not defined PY (
        py -%%V --version >nul 2>&1 && set "PY=py -%%V"
    )
)

:: -- Fallback: plain python --
if not defined PY (
    python --version >nul 2>&1 && set "PY=python"
)

if not defined PY (
    echo.
    echo  ══════════════════════════════════════════════════
    echo   [ERROR] Python NAHI mila system mein!
    echo  ══════════════════════════════════════════════════
    echo.
    echo   Python install karo pehle:
    echo.
    echo     1. Jao: https://www.python.org/downloads/
    echo     2. Download karo Python 3.12 ya usse upar
    echo     3. Install karte waqt "Add Python to PATH"
    echo        checkbox ZAROOR tick karo!
    echo     4. PC restart karo
    echo     5. Phir se ye file run karo.
    echo.
    goto :eof
)

for /f "tokens=*" %%A in ('!PY! --version 2^>^&1') do echo  [OK] Found: %%A
echo  [OK] Using command: !PY!
echo.

:: ═════════════════════════════════════════════════════
::  STEP 2: Create virtual environment
:: ═════════════════════════════════════════════════════
echo  [2/5] Checking virtual environment...
if exist ".venv\Scripts\python.exe" goto VENV_DONE

echo  [SETUP] Creating virtual environment...
!PY! -m venv .venv
if not exist ".venv\Scripts\python.exe" (
    echo  [ERROR] Virtual environment nahi ban paya!
    goto :eof
)
echo  [OK] Virtual environment created.
goto VENV_NEXT

:VENV_DONE
echo  [OK] Virtual environment exists.

:VENV_NEXT
echo.

:: ═════════════════════════════════════════════════════
::  STEP 3: Activate venv
:: ═════════════════════════════════════════════════════
echo  [3/5] Activating virtual environment...
call ".venv\Scripts\activate.bat"
echo  [OK] Activated.
echo.

:: ═════════════════════════════════════════════════════
::  STEP 4: Install pip dependencies
:: ═════════════════════════════════════════════════════
echo  [4/5] Checking dependencies...
if exist ".deps_installed" goto DEPS_DONE

echo  [SETUP] Installing packages (pehli baar time lagega)...
echo.
".venv\Scripts\pip.exe" install -r requirement.txt
if !errorlevel! neq 0 (
    echo.
    echo  [ERROR] Dependencies install fail!
    goto :eof
)
echo. > .deps_installed
echo.
echo  [OK] All packages installed.
goto DEPS_NEXT

:DEPS_DONE
echo  [OK] Already installed (delete .deps_installed to reinstall).

:DEPS_NEXT
echo.

:: ═════════════════════════════════════════════════════
::  STEP 5: Playwright browser
:: ═════════════════════════════════════════════════════
echo  [5/5] Checking Playwright browser...
if exist ".playwright_installed" goto PW_DONE

echo  [SETUP] Downloading Chromium browser (one time only)...
".venv\Scripts\python.exe" -m playwright install chromium
if !errorlevel! equ 0 (
    echo. > .playwright_installed
    echo  [OK] Playwright ready.
) else (
    echo  [WARN] Playwright fail - YouTube tool won't work.
)
goto PW_NEXT

:PW_DONE
echo  [OK] Playwright already installed.

:PW_NEXT

echo.
echo  ============================================
echo       Sab kuch ready hai Boss!
echo  ============================================
echo.

:: ═════════════════════════════════════════════════════
::  MENU: Choose mode
:: ═════════════════════════════════════════════════════
:MENU
echo  ──────────────────────────────────────────────────
echo.
echo    Kaise chalana hai Venom ko?
echo.
echo    [1]  Console Mode  (terminal mein text chat)
echo    [2]  Dev Mode      (LiveKit dev server + browser)
echo    [3]  Exit
echo.
echo  ──────────────────────────────────────────────────
echo.

set "choice="
set /p choice="  Apna option dalo (1, 2 ya 3): "

if "!choice!"=="1" goto CONSOLE
if "!choice!"=="2" goto DEV
if "!choice!"=="3" goto :eof

echo  [ERROR] Galat option! 1, 2 ya 3 dalo.
echo.
goto MENU

:CONSOLE
echo.
echo  Starting Venom in CONSOLE mode...
echo.
".venv\Scripts\python.exe" main.py console
echo.
echo  Venom band ho gaya. Phir milenge Boss!
goto :eof

:DEV
echo.
echo  Starting Venom in DEV mode (browser khulega)...
echo.
".venv\Scripts\python.exe" main.py dev
echo.
echo  Venom band ho gaya. Phir milenge Boss!
goto :eof
