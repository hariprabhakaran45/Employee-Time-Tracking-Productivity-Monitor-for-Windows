@echo off
echo ========================================
echo      CTION Final Distribution
echo ========================================
echo.

echo Step 1: Kill any running CTION processes...
taskkill /f /im "CTION.exe" >nul 2>&1
timeout /t 3 >nul

echo Step 2: Clean previous builds...
if exist "dist\CTION.exe" del "dist\CTION.exe" >nul 2>&1
if exist "CTION_Dist" rmdir /s /q "CTION_Dist" >nul 2>&1
del "CTION.spec" >nul 2>&1

echo Step 3: Build main application...
pyinstaller --onefile --windowed --icon=ction_logo.ico --hidden-import=pynput.keyboard._win32 --hidden-import=pynput.mouse._win32 --hidden-import=PIL --hidden-import=PIL._imaging --hidden-import=PIL._imagingft --hidden-import=pyautogui --hidden-import=pyscreeze --hidden-import=pythoncom --hidden-import=pywintypes --collect-all pynput --collect-all PIL --collect-all pyautogui --collect-all pyscreeze --name CTION main.py

echo Step 4: Create distribution folder...
mkdir "CTION_Dist" >nul 2>&1

echo Step 5: Copy files...
if exist "dist\CTION.exe" (
    copy "dist\CTION.exe" "CTION_Dist\CTION.exe" >nul
    echo ✅ CTION.exe copied
) else (
    echo ❌ ERROR: CTION.exe not built!
    pause
    exit /b 1
)

echo Step 6: Create proper installer script...
(
echo @echo off
echo echo ========================================
echo echo         CTION Auto-Installer
echo echo ========================================
echo echo.
echo set "APP_NAME=CTION"

echo.
echo echo Stopping any running instances...
echo taskkill /f /im "CTION.exe" ^>nul 2^>^&1
echo timeout /t 3 ^>nul
echo.
echo echo Removing old versions...
echo if exist "%%INSTALL_DIR%%" rmdir /s /q "%%INSTALL_DIR%%"
echo.
echo echo Installing...
echo if not exist "%%INSTALL_DIR%%" mkdir "%%INSTALL_DIR%%"
echo copy "%%~dp0CTION.exe" "%%INSTALL_DIR%%\CTION.exe"
echo.
echo echo Creating shortcut...
echo set "SHORTCUT=%%USERPROFILE%%\Desktop\CTION.lnk"
echo set "TARGET=%%INSTALL_DIR%%\CTION.exe"
echo.
echo powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%%SHORTCUT%%'); $Shortcut.TargetPath = '%%TARGET%%'; $Shortcut.WorkingDirectory = '%%INSTALL_DIR%%'; $Shortcut.IconLocation = '%%TARGET%%'; $Shortcut.Save()" ^>nul 2^>^&1
echo.
echo echo Installation complete!
echo echo Launching CTION...
echo start "" "%%TARGET%%"
echo.
echo pause
) > "CTION_Dist\Install_CTION.bat"

echo.
echo ✅ Distribution package created!
echo 📁 Folder: CTION_Dist
echo.
pause