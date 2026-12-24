@echo off
cd /d "%~dp0"
"C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe" make_static.py
if errorlevel 1 (
  echo.
  echo [FAILED] JSON error - check commas and quotes in occupations.json
) else (
  echo.
  echo [NEXT] Drag dist\index.html into the Netlify project page:
  echo        https://app.netlify.com/projects/career-plan-cn
)
echo.
pause