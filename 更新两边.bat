@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe
set GIT=C:\Program Files\Git\cmd\git.exe

echo [1/2] Building page...
"%PY%" make_static.py
if errorlevel 1 goto fail

echo [2/2] Pushing to GitHub...
"%GIT%" add -A
"%GIT%" -c user.name=mixian123987 -c user.email=mixian_366653@qq.com commit -m "update: rebuild site" >nul 2>&1
"%GIT%" push origin main
if errorlevel 1 goto fail

echo.
echo Done. Both sites update automatically (wait 1-2 minutes):
echo   GitHub Pages : https://mixian123987.github.io/career-plan-cn/
echo   Netlify      : https://career-plan-cn.netlify.app
echo.
pause
exit /b 0

:fail
echo.
echo FAILED - see message above.
pause
exit /b 1
