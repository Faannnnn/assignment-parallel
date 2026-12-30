@echo off
call compile.bat
if %errorlevel% neq 0 exit /b %errorlevel%
java -cp out dcrms.server.FacilityServer --host 127.0.0.1 --port 1099
