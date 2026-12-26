@echo off
chcp 65001 >nul
set "OUT=%USERPROFILE%\ai-course-voices"
mkdir "%OUT%" 2>nul
copy /y "%~dp0gemini_tts.py" "%OUT%\" >nul
copy /y "%~dp0samples.json" "%OUT%\" >nul
if exist "%~dp0lines_gemini.json" copy /y "%~dp0lines_gemini.json" "%OUT%\" >nul
if exist "%~dp0lines_canva.json" copy /y "%~dp0lines_canva.json" "%OUT%\" >nul
cd /d "%OUT%"
set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if exist gemini_key.txt (findstr /i "ECHO" gemini_key.txt >nul && del gemini_key.txt)
:ask
if exist gemini_key.txt goto havekey
echo.
echo Paste your Gemini API key here: RIGHT-CLICK inside this window, then press Enter.
set "KEY="
set /p KEY=
if "%KEY%"=="" (echo Nothing was pasted. Please right-click to paste the key. & goto ask)
>gemini_key.txt echo %KEY%
findstr /c:" " gemini_key.txt >nul && (del gemini_key.txt & echo It looks like more than one key was pasted. Please paste only once. & goto ask)
:havekey
cls
echo Key saved on this computer only.
echo Installing Gemini tool...
"%PY%" -m pip install --user -q -U --disable-pip-version-check "google-genai>=1.20" > glog.txt 2>&1
echo Creating voices, this takes a few minutes. Please wait...
set "JOB=samples.json"
if exist lines_gemini.json set "JOB=lines_gemini.json"
if exist lines_canva.json set "JOB=lines_canva.json"
"%PY%" gemini_tts.py %JOB% >> glog.txt 2>&1
echo FINISHED>>glog.txt
echo Done. This window will close.
timeout /t 5 >nul
