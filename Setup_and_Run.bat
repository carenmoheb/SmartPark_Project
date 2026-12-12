@echo off
setlocal
cd /d "%~dp0"

set "PY_CMD=py"
%PY_CMD% --version >nul 2>&1
if errorlevel 1 set "PY_CMD=python"

%PY_CMD% -m pip install -r requirements.txt
if errorlevel 1 goto failed

where cl >nul 2>&1
if errorlevel 1 (
    for /f "usebackq delims=" %%I in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath 2^>nul`) do (
        if exist "%%I\VC\Auxiliary\Build\vcvars64.bat" call "%%I\VC\Auxiliary\Build\vcvars64.bat"
    )
)
where cl >nul 2>&1
if not errorlevel 1 (
    set "DISTUTILS_USE_SDK=1"
    set "MSSdk=1"
)

pushd Integration
%PY_CMD% setup.py build_ext --inplace --force
if errorlevel 1 goto failed
popd

%PY_CMD% -m Tests.DatabaseTest
if errorlevel 1 goto failed
%PY_CMD% -m Tests.DriverTest
if errorlevel 1 goto failed
%PY_CMD% -m Tests.ScheduleTest
if errorlevel 1 goto failed
%PY_CMD% -m Tests.MigrationAndSyncTest
if errorlevel 1 goto failed

%PY_CMD% -m Frontend.app
if errorlevel 1 goto failed
exit /b 0

:failed
echo Setup or launch failed. Check the error above and use MSVC x64 with C++17.
pause
exit /b 1
