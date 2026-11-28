@echo off
setlocal
cd /d "%~dp0"
set "PLM_CLONE=%ProgramFiles%\pyRevit-Master"
set "PLM_CLI=%PLM_CLONE%\bin\pyrevit.exe"
set "PLM_REVIT=D:\Revit\Revit 2026\Revit.exe"
if not exist "%PLM_CLI%" goto failed
if not exist "%PLM_REVIT%" goto failed
if not exist "%~dp0bim\pyrevit\PlumbingEngine.extension\extension.json" goto failed
"%PLM_CLI%" clones add PlumbingEngine2026 "%PLM_CLONE%"
if errorlevel 1 (
  "%PLM_CLI%" clones info PlumbingEngine2026 || goto failed
)
"%PLM_CLI%" extensions paths add "%~dp0bim\pyrevit" || goto failed
if not exist "%APPDATA%\Autodesk\Revit\Addins\2026\pyRevit.addin" (
  "%PLM_CLI%" attach PlumbingEngine2026 default 2026 || goto failed
)
if not exist "%APPDATA%\Autodesk\Revit\Addins\2026\pyRevit.addin" goto failed
set "PLM_CPYTHON_HOME=%PLM_CLONE%\bin\cengines\CPY3123"
echo Registered Plumbing Engine for Revit 2026.
echo If Revit 2026 is already running, close it normally and reopen it.
if exist "%~dp0..\Start Engine.cmd" start "Plumbing Engine" "%ComSpec%" /c call "%~dp0..\Start Engine.cmd"
start "" "%PLM_REVIT%"
exit /b 0
:failed
echo Connection setup failed. Review the messages above.
pause
exit /b 1
