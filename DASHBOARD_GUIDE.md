# 📊 Dashboard Auto-Update Guide

## ✅ How Dashboard Updates Work Now

Your dashboard **automatically refreshes every 3 seconds** and shows:

### Real-Time Updates Include:
✅ **Statistics Cards** - Total requests, pass rate, anomalies, blocked requests  
✅ **Charts** - Method distribution, anomaly scores, validation status, traffic timeline  
✅ **Request Logs Table** - All API requests with timestamps, decisions, and scores  
✅ **Search & Filter** - Find specific requests by endpoint or method  

---

## 🚀 How to Use Dashboard

### 1️⃣ **Start the Server** (Terminal 1)
```powershell
cd c:\Users\kumar\OneDrive\Desktop\project1
python app_simple.py
```

### 2️⃣ **Open Dashboard in Browser** (Any time)
```
http://localhost:5000/
```
or
```
http://localhost:5000/dashboard.html
```

### 3️⃣ **Send API Requests** (Terminal 2)
```powershell
$body = '{"username":"test","password":"pass"}'
Invoke-WebRequest -Uri "http://localhost:5000/login" -Method POST -Body $body -Headers @{"Content-Type"="application/json"} -UseBasicParsing
```

### 4️⃣ **Watch Dashboard Update** 
The dashboard updates automatically every 3 seconds - **no need to refresh!**

---

## 📈 What You'll See Update

| Item | Updates When | Refresh Rate |
|------|---------|---|
| **Total Requests** | New request arrives | Every 3 seconds |
| **Pass Rate %** | Request validated | Every 3 seconds |
| **Anomalies Count** | Anomaly detected | Every 3 seconds |
| **Blocked Requests** | Decision = BLOCK | Every 3 seconds |
| **Charts** | Any statistics change | Every 3 seconds |
| **Request Logs Table** | New request logged | Every 3 seconds |

---

## 🔄 Manual Refresh

If you want to refresh immediately instead of waiting 3 seconds:

**Click the "🔄 Refresh" button** in the logs section

---

## 🧪 Test Scenario

**Terminal 1:** Start server
```powershell
python app_simple.py
```

**Browser:** Open dashboard
```
http://localhost:5000/
```

**Terminal 2:** Send requests
```powershell
# Send 5 requests in a row
for ($i=1; $i -le 5; $i++) {
    $body = '{"username":"user'+$i+'","password":"pass'+$i+'"}'
    Invoke-WebRequest -Uri "http://localhost:5000/login" -Method POST -Body $body -Headers @{"Content-Type"="application/json"} -UseBasicParsing
    Start-Sleep -Seconds 1
}
```

**Result:** Dashboard shows:
- ✅ Total Requests: 5
- ✅ Request Logs: All 5 requests visible
- ✅ Charts: Updated in real-time
- ✅ Statistics: All counts updated

---

## ✨ Features

✅ **Auto-Refresh** - Every 3 seconds without clicking  
✅ **Search & Filter** - Find requests by endpoint or method  
✅ **Real-Time Charts** - Visual data updates  
✅ **Detailed Logs** - Timestamp, method, endpoint, decision, anomaly score  
✅ **Status Badges** - ALLOW/BLOCK decisions with color coding  

---

## 📝 Notes

- Dashboard auto-refreshes **every 3 seconds** (3000ms)
- You can change this in the code: `setInterval(refreshLogs, 3000);`
- Showing last **100 requests** on dashboard
- Works with both WebSocket and polling (falls back gracefully)

**Your dashboard is now fully auto-updating!** 🎉
