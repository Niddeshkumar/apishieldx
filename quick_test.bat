@echo off
REM Quick API Testing Script

echo.
echo ========== APIShieldX Quick Test ==========
echo.

REM Test 1: Valid Login
echo [Test 1] Valid Login Request...
powershell -Command ^
"$body = @{'username'='testuser'; 'password'='pass123'} | ConvertTo-Json; " ^
"Invoke-WebRequest -Uri 'http://localhost:5000/login' -Method POST -Body $body -Headers @{'Content-Type'='application/json'} -UseBasicParsing | ConvertTo-Json"
echo.

REM Test 2: Get Statistics
echo [Test 2] Get Statistics...
powershell -Command "Invoke-WebRequest -Uri 'http://localhost:5000/api/stats' -UseBasicParsing | ConvertTo-Json"
echo.

REM Test 3: Get Recent Logs
echo [Test 3] Get Recent Logs (last 5)...
powershell -Command "Invoke-WebRequest -Uri 'http://localhost:5000/api/logs?limit=5' -UseBasicParsing | ConvertTo-Json"
echo.

REM Test 4: Invalid Endpoint (should be blocked)
echo [Test 4] Invalid Endpoint (should return 404)...
powershell -Command "Invoke-WebRequest -Uri 'http://localhost:5000/invalid' -Method POST -UseBasicParsing -ErrorAction SilentlyContinue | ConvertTo-Json" 2>&1
echo.

echo ========== Test Complete ==========
pause
