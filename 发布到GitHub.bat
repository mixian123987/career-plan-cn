@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe

echo [1/3] Building static page...
"%PY%" make_static.py
if errorlevel 1 goto fail

echo [2/3] Committing...
git add -A
git -c user.name=mixian123987 -c user.email=mixian_366653@qq.com commit -m "update: rebuild site"

echo [3/3] Pushing to GitHub...
git push origin main
if errorlevel 1 goto fail

echo.
echo Done. https://mixian123987.github.io/career-plan-cn/
echo (GitHub Pages needs about 1 minute to refresh)
pause
exit /b 0

:fail
echo.
echo FAILED - see message above.
pause
exit /b 1
