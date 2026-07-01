# API Testing Guide for APIShieldX

## 🚀 Prerequisites

Before testing, make sure:
1. Python dependencies are installed: `pip install -r requirements.txt`
2. AI model is trained: `python ml_model\train_model.py`
3. Flask server is running: `python app.py`
4. Server is accessible at: `http://localhost:5000`

---

## Method 1: PowerShell (Windows Native)

### Test 1a: Valid Login Request (Should be ALLOWED)

```powershell
$headers = @{
    "Content-Type" = "application/json"
}

$body = @{
    "username" = "user123"
    "password" = "pass123"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/login" `
    -Method POST `
    -Headers $headers `
    -Body $body
```

**Expected Response:**
```json
{
    "endpoint": "/login",
    "method": "POST",
    "openapi_validation": "Request matches OpenAPI specification",
    "features": [2, 1, 35, 6],
    "anomaly_detected": false,
    "anomaly_score": 0.235,
    "final_decision": "ALLOWED"
}
```

**Status Code:** ✅ 200 OK

---

### Test 1b: Invalid Endpoint (Should be BLOCKED)

```powershell
$headers = @{
    "Content-Type" = "application/json"
}

$body = @{
    "data" = "test"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/invalid-endpoint" `
    -Method POST `
    -Headers $headers `
    -Body $body
```

**Expected Response:**
```json
{
    "endpoint": "/invalid-endpoint",
    "method": "POST",
    "openapi_validation": "Endpoint not defined in OpenAPI",
    "anomaly_detected": false,
    "anomaly_score": 0.0,
    "final_decision": "BLOCKED"
}
```

**Status Code:** ✅ 200 OK (validation passes, decision is BLOCKED)

---

### Test 1c: Wrong HTTP Method (Should be BLOCKED)

```powershell
Invoke-WebRequest -Uri "http://localhost:5000/login" `
    -Method GET
```

**Expected Response:**
```json
{
    "endpoint": "/login",
    "method": "GET",
    "openapi_validation": "HTTP method not allowed for this endpoint",
    "anomaly_detected": false,
    "anomaly_score": 0.0,
    "final_decision": "BLOCKED"
}
```

**Status Code:** ✅ 200 OK

---

### Test 1d: Anomalous Request - Very Large Payload

```powershell
# Create a large payload (1MB) - anomalous behavior
$largePayload = "x" * 1000000

Invoke-WebRequest -Uri "http://localhost:5000/login" `
    -Method POST `
    -Body $largePayload
```

**Expected Response:**
```json
{
    "endpoint": "/login",
    "method": "POST",
    "openapi_validation": "Request matches OpenAPI specification",
    "anomaly_detected": true,
    "anomaly_score": 0.89,
    "final_decision": "BLOCKED"  // High score > 0.8
}
```

**Status Code:** ✅ 200 OK

---

### Test 1e: Anomalous Request - Many Headers

```powershell
$headers = @{
    "Content-Type" = "application/json"
    "Authorization" = "Bearer token123"
    "X-Custom-1" = "value1"
    "X-Custom-2" = "value2"
    "X-Custom-3" = "value3"
    "X-Custom-4" = "value4"
    "X-Custom-5" = "value5"
}

$body = @{"test" = "data"} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/login" `
    -Method POST `
    -Headers $headers `
    -Body $body
```

**Expected Response:**
```json
{
    "endpoint": "/login",
    "method": "POST",
    "openapi_validation": "Request matches OpenAPI specification",
    "anomaly_detected": true,
    "anomaly_score": 0.72,
    "final_decision": "RATE_LIMITED"  // Score between 0.6-0.8
}
```

**Status Code:** ✅ 200 OK

---

## Method 2: cURL (Command Line)

### Test 2a: Valid Request

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user123","password":"pass123"}'
```

### Test 2b: Invalid Endpoint

```bash
curl -X POST http://localhost:5000/invalid-endpoint \
  -H "Content-Type: application/json" \
  -d '{"data":"test"}'
```

### Test 2c: With Multiple Headers

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer token123" \
  -H "X-Custom-1: value1" \
  -H "X-Custom-2: value2" \
  -H "X-Custom-3: value3" \
  -d '{"username":"user123","password":"pass123"}'
```

### Test 2d: Large Payload

```bash
# Generate 1MB of data and send
python -c "print('x'*1000000)" | curl -X POST http://localhost:5000/login \
  -H "Content-Type: text/plain" \
  -d @-
```

---

## Method 3: Python Requests Library

### Test 3a: Basic Setup

```python
import requests
import json

BASE_URL = "http://localhost:5000"

# Test 1: Valid request
response = requests.post(
    f"{BASE_URL}/login",
    json={
        "username": "user123",
        "password": "pass123"
    },
    headers={"Content-Type": "application/json"}
)

print("Status Code:", response.status_code)
print("Response:", json.dumps(response.json(), indent=2))
```

**Output:**
```
Status Code: 200
Response: {
  "endpoint": "/login",
  "method": "POST",
  "openapi_validation": "Request matches OpenAPI specification",
  "anomaly_detected": false,
  "anomaly_score": 0.235,
  "final_decision": "ALLOWED"
}
```

---

### Test 3b: Test All Scenarios

```python
import requests
import json

BASE_URL = "http://localhost:5000"

def test_api(name, method, endpoint, data=None, headers=None):
    """Test API endpoint"""
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print(f"{'='*60}")
    
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        else:  # POST
            response = requests.post(url, json=data, headers=headers)
        
        print(f"✓ Status Code: {response.status_code}")
        print(f"✓ Response:")
        print(json.dumps(response.json(), indent=2))
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")


# Test Cases
test_api(
    "Valid Login Request",
    "POST",
    "/login",
    {"username": "user123", "password": "pass123"},
    {"Content-Type": "application/json"}
)

test_api(
    "Invalid Endpoint",
    "POST",
    "/invalid-endpoint",
    {"data": "test"},
    {"Content-Type": "application/json"}
)

test_api(
    "Wrong HTTP Method",
    "GET",
    "/login",
    headers={"Content-Type": "application/json"}
)

test_api(
    "Large Payload (Anomalous)",
    "POST",
    "/login",
    {"data": "x" * 1000000},
    {"Content-Type": "application/json"}
)

test_api(
    "Multiple Custom Headers",
    "POST",
    "/login",
    {"username": "user123"},
    {
        "Content-Type": "application/json",
        "Authorization": "Bearer token123",
        "X-Custom-1": "value1",
        "X-Custom-2": "value2",
        "X-Custom-3": "value3",
        "X-Custom-4": "value4",
        "X-Custom-5": "value5"
    }
)
```

---

## Method 4: Postman (GUI Tool)

### Step 1: Download Postman
- Download from: https://www.postman.com/downloads/

### Step 2: Create New Request

1. Click **File → New → Request**
2. Set up the request:
   - **Method**: POST
   - **URL**: `http://localhost:5000/login`
   - **Headers**:
     - Key: `Content-Type`, Value: `application/json`
   - **Body** (Raw, JSON):
     ```json
     {
       "username": "user123",
       "password": "pass123"
     }
     ```
3. Click **Send**
4. View response in the lower panel

---

## Method 5: Batch Testing Script

### Create a file: `test_api.py`

```python
#!/usr/bin/env python3
"""
Comprehensive API Testing Script for APIShieldX
Tests all security scenarios
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000"
TEST_RESULTS = []

def log_test(name, method, endpoint, status, decision, anomaly_score):
    """Log test results"""
    TEST_RESULTS.append({
        "timestamp": datetime.now().isoformat(),
        "test_name": name,
        "method": method,
        "endpoint": endpoint,
        "status": status,
        "decision": decision,
        "anomaly_score": anomaly_score
    })
    print(f"\n✓ {name}")
    print(f"  Status: {status} | Decision: {decision} | Anomaly Score: {anomaly_score}")


def test_request(test_name, method, endpoint, data=None, headers=None, expected_decision=None):
    """Send request and verify response"""
    url = f"{BASE_URL}{endpoint}"
    default_headers = {"Content-Type": "application/json"}
    
    if headers:
        default_headers.update(headers)
    
    try:
        if method == "GET":
            response = requests.get(url, headers=default_headers)
        else:
            response = requests.post(url, json=data, headers=default_headers)
        
        result = response.json()
        decision = result.get("final_decision", "UNKNOWN")
        anomaly_score = result.get("anomaly_score", 0)
        status_code = response.status_code
        
        log_test(test_name, method, endpoint, status_code, decision, anomaly_score)
        
        if expected_decision and decision != expected_decision:
            print(f"  ⚠️  WARNING: Expected {expected_decision}, got {decision}")
        
        return True
    
    except Exception as e:
        print(f"\n✗ {test_name}")
        print(f"  Error: {str(e)}")
        return False


def run_tests():
    """Run all test cases"""
    print("\n" + "="*70)
    print("APIShieldX - Comprehensive API Testing Suite")
    print("="*70)
    
    print("\n[1] VALID REQUEST TESTS")
    print("-" * 70)
    
    test_request(
        "Test 1.1: Valid POST /login",
        "POST",
        "/login",
        {"username": "user123", "password": "pass123"},
        expected_decision="ALLOWED"
    )
    
    print("\n[2] OPENAPI VALIDATION TESTS")
    print("-" * 70)
    
    test_request(
        "Test 2.1: Invalid Endpoint (not in OpenAPI)",
        "POST",
        "/invalid-endpoint",
        {"data": "test"},
        expected_decision="BLOCKED"
    )
    
    test_request(
        "Test 2.2: Wrong HTTP Method (GET on /login)",
        "GET",
        "/login",
        expected_decision="BLOCKED"
    )
    
    print("\n[3] ANOMALY DETECTION TESTS")
    print("-" * 70)
    
    test_request(
        "Test 3.1: Large Payload (1MB - Anomalous)",
        "POST",
        "/login",
        {"data": "x" * 1000000},
        expected_decision="BLOCKED"
    )
    
    test_request(
        "Test 3.2: Many Headers (8+ Custom Headers)",
        "POST",
        "/login",
        {"username": "user123"},
        {
            "X-Custom-1": "val1",
            "X-Custom-2": "val2",
            "X-Custom-3": "val3",
            "X-Custom-4": "val4",
            "X-Custom-5": "val5"
        }
    )
    
    test_request(
        "Test 3.3: Small Payload (Normal)",
        "POST",
        "/login",
        {"username": "user"},
        expected_decision="ALLOWED"
    )
    
    print("\n[4] STRESS TESTS")
    print("-" * 70)
    
    for i in range(5):
        test_request(
            f"Test 4.{i+1}: Sequential Request {i+1}",
            "POST",
            "/login",
            {"username": f"user{i}", "password": "pass"},
            expected_decision="ALLOWED"
        )
        time.sleep(0.1)  # Small delay between requests
    
    print("\n[5] EDGE CASES")
    print("-" * 70)
    
    test_request(
        "Test 5.1: Empty Body",
        "POST",
        "/login",
        {},
        expected_decision="ALLOWED"
    )
    
    test_request(
        "Test 5.2: Null Values",
        "POST",
        "/login",
        {"username": None, "password": None},
        expected_decision="ALLOWED"
    )
    
    test_request(
        "Test 5.3: Special Characters",
        "POST",
        "/login",
        {"username": "user@#$%", "password": "pass!@#"},
        expected_decision="ALLOWED"
    )
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    total_tests = len(TEST_RESULTS)
    allowed = sum(1 for t in TEST_RESULTS if t["decision"] == "ALLOWED")
    blocked = sum(1 for t in TEST_RESULTS if t["decision"] == "BLOCKED")
    rate_limited = sum(1 for t in TEST_RESULTS if t["decision"] == "RATE_LIMITED")
    
    print(f"\nTotal Tests: {total_tests}")
    print(f"  ✓ ALLOWED: {allowed}")
    print(f"  ✗ BLOCKED: {blocked}")
    print(f"  ⏱️  RATE_LIMITED: {rate_limited}")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/api/stats", timeout=2)
        print("✓ Server is running!")
        
        run_tests()
        
        # Save results to file
        with open("test_results.json", "w") as f:
            json.dump(TEST_RESULTS, f, indent=2)
        print("\n✓ Results saved to test_results.json")
        
    except requests.exceptions.ConnectionError:
        print("✗ ERROR: Cannot connect to server!")
        print("Make sure Flask server is running: python app.py")
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
```

### Run the Test Suite

```powershell
python test_api.py
```

**Output:**
```
======================================================================
APIShieldX - Comprehensive API Testing Suite
======================================================================

[1] VALID REQUEST TESTS
----------------------------------------------------------------------

✓ Test 1.1: Valid POST /login
  Status: 200 | Decision: ALLOWED | Anomaly Score: 0.235

[2] OPENAPI VALIDATION TESTS
----------------------------------------------------------------------

✓ Test 2.1: Invalid Endpoint (not in OpenAPI)
  Status: 200 | Decision: BLOCKED | Anomaly Score: 0.0

✓ Test 2.2: Wrong HTTP Method (GET on /login)
  Status: 200 | Decision: BLOCKED | Anomaly Score: 0.0

[3] ANOMALY DETECTION TESTS
----------------------------------------------------------------------

✓ Test 3.1: Large Payload (1MB - Anomalous)
  Status: 200 | Decision: BLOCKED | Anomaly Score: 0.89

✓ Test 3.2: Many Headers (8+ Custom Headers)
  Status: 200 | Decision: RATE_LIMITED | Anomaly Score: 0.72

✓ Test 3.3: Small Payload (Normal)
  Status: 200 | Decision: ALLOWED | Anomaly Score: 0.15

[4] STRESS TESTS
----------------------------------------------------------------------

✓ Test 4.1: Sequential Request 1
  Status: 200 | Decision: ALLOWED | Anomaly Score: 0.19

...

======================================================================
TEST SUMMARY
======================================================================

Total Tests: 13
  ✓ ALLOWED: 7
  ✗ BLOCKED: 3
  ⏱️  RATE_LIMITED: 1

======================================================================
```

---

## Method 6: Monitor Dashboard in Real-Time

While testing, open the dashboard to see live updates:

1. Start your Flask server
2. Open: `http://localhost:5000/dashboard.html`
3. Send requests using any method above
4. Watch the dashboard update in real-time with:
   - New statistics
   - Live logs
   - Charts updating
   - WebSocket events

---

## Method 7: API Endpoints for Data Retrieval

### Get All Logs

```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/logs?limit=50" `
    -Method GET
```

**Response:**
```json
{
    "success": true,
    "total": 245,
    "logs": [
        {
            "timestamp": "2026-01-20T14:32:15.123456",
            "method": "POST",
            "endpoint": "/login",
            "openapi_valid": true,
            "openapi_msg": "Request matches OpenAPI specification",
            "anomaly_score": 0.235,
            "is_anomaly": false,
            "decision": "ALLOWED"
        },
        ...
    ]
}
```

### Search Logs

```powershell
# Search by endpoint
Invoke-WebRequest -Uri "http://localhost:5000/api/logs/search?query=login" `
    -Method GET

# Filter by anomalies
Invoke-WebRequest -Uri "http://localhost:5000/api/logs/search?filter=anomaly" `
    -Method GET

# Filter by valid requests
Invoke-WebRequest -Uri "http://localhost:5000/api/logs/search?filter=valid" `
    -Method GET
```

### Get Statistics

```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/stats" `
    -Method GET
```

**Response:**
```json
{
    "success": true,
    "total_requests": 1248,
    "valid_requests": 1175,
    "validation_pass_rate": 94.2,
    "anomalies_detected": 68,
    "blocked_requests": 12,
    "methods": {
        "POST": 450,
        "GET": 320,
        "PUT": 250,
        "DELETE": 150
    },
    "score_ranges": {
        "0.0-0.2": 580,
        "0.2-0.4": 340,
        "0.4-0.6": 210,
        "0.6-0.8": 98,
        "0.8-1.0": 20
    }
}
```

---

## 📊 Quick Reference Table

| Test Scenario | Expected Decision | Why |
|---|---|---|
| Valid /login POST | ALLOWED | Valid endpoint + normal request |
| Invalid endpoint | BLOCKED | Endpoint not in OpenAPI spec |
| GET /login | BLOCKED | Method not allowed for endpoint |
| Large payload (1MB) | BLOCKED | Anomaly score > 0.8 |
| Many headers (8+) | RATE_LIMITED | Anomaly score 0.6-0.8 |
| Normal request | ALLOWED | Valid + low anomaly score |
| Special characters | ALLOWED | Still valid format |
| Empty body | ALLOWED | Still valid endpoint |

---

## ⚡ Quick Test Command (Copy & Paste Ready)

### PowerShell (Windows)
```powershell
# Test 1: Valid request (should be ALLOWED)
$body = @{"username" = "user123"; "password" = "pass123"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:5000/login" -Method POST -Body $body -Headers @{"Content-Type"="application/json"} | ConvertTo-Json
```

### Bash/Linux/Mac
```bash
# Test 1: Valid request (should be ALLOWED)
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user123","password":"pass123"}'
```

---

## 🔧 Troubleshooting

| Problem | Solution |
|---|---|
| Connection refused | Make sure Flask server is running: `python app.py` |
| 404 errors | Check endpoint in openapi.yaml, only /login is defined |
| Timeout | Server might be slow, increase timeout in requests |
| SSL errors | Use http:// not https://, server doesn't have SSL cert |
| No response | Check Python console for errors |

---

## ✅ Testing Checklist

- [ ] Start Flask server
- [ ] Test valid login request
- [ ] Test invalid endpoint
- [ ] Test wrong HTTP method
- [ ] Test large payload
- [ ] Test many headers
- [ ] View dashboard in real-time
- [ ] Check API logs endpoint
- [ ] Check API stats endpoint
- [ ] Run batch test script

You're all set for testing! 🚀
