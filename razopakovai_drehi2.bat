@echo off
rem Razopakova rizite i poturite v igrata i iztriva arhivite (Claude, 07.12.2026)
cd /d "%~dp0"
for %%f in (drehi_chast*.zip) do (
  tar -xf "%%f"
  if not errorlevel 1 del "%%f"
)
echo Gotovo - rizite i poturite sa v igrata.
pause
(goto) 2>nul & del "%~f0"
