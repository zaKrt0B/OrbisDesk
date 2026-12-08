@echo off
rem Joins the 19 parts into OrbisDesk.pkg and checks its SHA-256.
cd /d "%~dp0"
copy /b OrbisDesk.pkg.001+OrbisDesk.pkg.002+OrbisDesk.pkg.003+OrbisDesk.pkg.004+OrbisDesk.pkg.005+OrbisDesk.pkg.006+OrbisDesk.pkg.007+OrbisDesk.pkg.008+OrbisDesk.pkg.009+OrbisDesk.pkg.010+OrbisDesk.pkg.011+OrbisDesk.pkg.012+OrbisDesk.pkg.013+OrbisDesk.pkg.014+OrbisDesk.pkg.015+OrbisDesk.pkg.016+OrbisDesk.pkg.017+OrbisDesk.pkg.018+OrbisDesk.pkg.019 OrbisDesk.pkg >nul || (echo ERROR: a part is missing. Download all 19 parts. & pause & exit /b 1)
certutil -hashfile OrbisDesk.pkg SHA256 | findstr /i /x "67b22b28f766e929f62b71149fded6b01d458de15d78ae97a4400a4710d84611" >nul && (echo OK: OrbisDesk.pkg is complete and correct.) || (echo ERROR: checksum does not match. Download the parts again.)
pause
