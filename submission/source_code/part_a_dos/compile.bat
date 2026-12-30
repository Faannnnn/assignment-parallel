@echo off
if not exist out mkdir out
javac -d out src\dcrms\common\*.java src\dcrms\server\*.java src\dcrms\client\*.java
if %errorlevel% neq 0 exit /b %errorlevel%
echo Compilation successful.
