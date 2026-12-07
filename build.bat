@echo off
REM Pravi RealLife.exe za uchenicite - na tyah NE im tryabva Python.
REM Pusni s dvoen klik. Na kraya ima RealLife.zip - tova se dava na uchenicite.
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   Real Life - BUILD (RealLife.exe)
echo ============================================
echo.
set PY=
py -3.12 --version >nul 2>&1 && set PY=py -3.12
if "%PY%"=="" py -3 --version >nul 2>&1 && set PY=py -3
if "%PY%"=="" set PY=python

echo 1) Instaliram PyInstaller...
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo GRESHKA: PyInstaller ne se instalira. Pusni purvo install.bat.
  pause
  exit /b 1
)

echo.
echo 2) Sglobyavam igrata ^(1-2 minuti^)...
if exist build rmdir /s /q build
if exist dist\RealLife rmdir /s /q dist\RealLife
%PY% -m PyInstaller --noconfirm --clean --windowed --name RealLife --icon ikona.ico main.py
if errorlevel 1 (
  echo GRESHKA pri sglobyavaneto. Snimai ekrana i mi go pokazhi.
  pause
  exit /b 1
)

echo.
echo 3) Kopiram kartinkite, kartite, pesnite...
xcopy /e /i /q /y data dist\RealLife\data >nul
xcopy /e /i /q /y assets dist\RealLife\assets >nul
copy /y PROCHETI.txt dist\RealLife\ >nul
REM Klyuchat za oblachniya model i zapisa na uchitelya NE otivat pri uchenicite
if exist dist\RealLife\data\umni_kluch.json del dist\RealLife\data\umni_kluch.json
if exist dist\RealLife\data\saves rmdir /s /q dist\RealLife\data\saves

echo.
echo 4) Proverka na gotovata igra...
if exist dist\RealLife\selftest.txt del dist\RealLife\selftest.txt
start "" /wait dist\RealLife\RealLife.exe --selftest
type dist\RealLife\selftest.txt
findstr /b "OK" dist\RealLife\selftest.txt >nul
if errorlevel 1 (
  echo.
  echo Proverkata NE mina. Snimai ekrana i mi go pokazhi.
  pause
  exit /b 1
)
del dist\RealLife\selftest.txt

echo.
echo 5) Pravya RealLife.zip...
if exist RealLife.zip del RealLife.zip
powershell -NoProfile -Command "Compress-Archive -Path 'dist\RealLife' -DestinationPath 'RealLife.zip' -Force"

echo.
echo 6) Pravya instalatora RealLife_Setup.exe ^(Inno Setup^)...
call :namery_iscc
if "%ISCC%"=="" (
  echo Inno Setup ne e nameren. Opitvam da go instaliram...
  winget install -e --id JRSoftware.InnoSetup --accept-package-agreements --accept-source-agreements
  call :namery_iscc
)
if "%ISCC%"=="" (
  echo.
  echo Inno Setup ne se instalira - instalatorat NE e napraven.
  echo Instalirai go ot https://jrsoftware.org/isdl.php i pusni build.bat pak.
  echo RealLife.zip e gotov i mozhe da se polzva i bez instalator.
  pause
  exit /b 0
)
if exist RealLife_Setup.exe del RealLife_Setup.exe
"%ISCC%" /Q RealLife.iss
if errorlevel 1 (
  echo GRESHKA pri instalatora. Snimai ekrana i mi go pokazhi.
  pause
  exit /b 1
)

echo.
echo ============================================
echo   GOTOVO!
echo   RealLife_Setup.exe - instalator kato na normalna igra
echo                        ^(ikona na desktopa, v menyuto Start, deinstalirane^)
echo   RealLife.zip       - sashtata igra bez instalirane
echo   Dai na uchenicite RealLife_Setup.exe.
echo ============================================
pause
exit /b 0

:namery_iscc
set ISCC=
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
REM Inno Setup moje da e i na drug disk (D:, E:) ili v PATH
for %%D in (C D E F) do if exist "%%D:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC=%%D:\Program Files\Inno Setup 6\ISCC.exe"
for %%D in (C D E F) do if exist "%%D:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC=%%D:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if "%ISCC%"=="" for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do set "ISCC=%%I"
exit /b 0
