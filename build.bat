@echo off
REM Build the standalone WE2110-Panel.exe (single file, no .NET required).
REM Requires: pip install pyinstaller PySide6 pyserial

setlocal
echo.
echo === WE2110 Panel - build ===
echo.

python -m PyInstaller --noconfirm --clean WE2110-Panel.spec
if errorlevel 1 goto failed

echo.
echo Build finished: dist\WE2110-Panel.exe
dir /b /s dist\WE2110-Panel.exe
goto end

:failed
echo.
echo Build FAILED.
exit /b 1

:end
endlocal
