@echo off
REM APIShieldX Test Script - Simple and Easy to Use

echo.
echo ============================================================
echo         APIShieldX - API Testing Script
echo ============================================================
echo.

REM Test 1: Valid Login Request
echo Test 1: Sending valid POST /login request...
echo.

powershell -Command ^
"$body = @{'username' = 'user123'; 'password' = 'pass123'} | ConvertTo-Json; " ^
"$response = Invoke-WebRequest -Uri 'http://localhost:5000/login' -Method POST -Body $body -Headers @{'Content-Type'='application/json'} -ErrorAction SilentlyContinue; " ^
"if ($response) { " ^
"  Write-Host 'Status: 200 OK' -ForegroundColor Green; " ^
"  Write-Host 'Response:' ; " ^
"  $response.Content | ConvertFrom-Json | ConvertTo-Json; " ^
"} else { " ^
"  Write-Host 'ERROR: Cannot connect to server!' -ForegroundColor Red; " ^
"}"

echo.
echo ============================================================
echo Test 2: Getting Statistics...
echo.

powershell -Command ^
"$response = Invoke-WebRequest -Uri 'http://localhost:5000/api/stats' -Method GET -ErrorAction SilentlyContinue; " ^
"if ($response) { " ^
"  $data = $response.Content | ConvertFrom-Json; " ^
"  Write-Host 'Total Requests: '$data.total_requests -ForegroundColor Green; " ^
"  Write-Host 'Valid Requests: '$data.valid_requests; " ^
"  Write-Host 'Pass Rate: '$data.validation_pass_rate'%'; " ^
"  Write-Host 'Anomalies: '$data.anomalies_detected; " ^
"  Write-Host 'Blocked: '$data.blocked_requests; " ^
"} else { " ^
"  Write-Host 'ERROR: Cannot connect to server!' -ForegroundColor Red; " ^
"}"

echo.
echo ============================================================
echo Test 3: Retrieving Logs...
echo.

powershell -Command ^
"$response = Invoke-WebRequest -Uri 'http://localhost:5000/api/logs?limit=5' -Method GET -ErrorAction SilentlyContinue; " ^
"if ($response) { " ^
"  $data = $response.Content | ConvertFrom-Json; " ^
"  Write-Host 'Total logs: '$data.total -ForegroundColor Green; " ^
"  Write-Host 'Recent logs:'; " ^
"  foreach ($log in $data.logs) { " ^
"    Write-Host '  - '$log.method' '$log.endpoint' - '$log.decision; " ^
"  } " ^
"} else { " ^
"  Write-Host 'ERROR: Cannot connect to server!' -ForegroundColor Red; " ^
"}"

echo.
echo ============================================================
echo All tests completed!
echo ============================================================
echo.
pause
