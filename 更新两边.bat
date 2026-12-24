@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe

echo [1/3] Building page...
"%PY%" make_static.py
if errorlevel 1 goto fail

echo [2/3] Pushing to GitHub (Pages updates by itself)...
git add -A
git -c user.name=mixian123987 -c user.email=mixian_366653@qq.com commit -m "update: rebuild site" >nul 2>&1
git push origin main
if errorlevel 1 goto fail

echo [3/3] Opening Netlify to publish the same file...
start "" "https://app.netlify.com/projects/career-plan-cn/overview"
echo.
echo GitHub Pages : https://mixian123987.github.io/career-plan-cn/   (ready in ~1 min)
echo Netlify      : drag  dist\index.html  into the page that just opened,
echo                then click "Publish new version".
pause
exit /b 0

:fail
echo.
echo FAILED - see message above.
pause
exit /b 1
