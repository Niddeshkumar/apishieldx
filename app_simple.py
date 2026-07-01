from flask import Flask, request, jsonify, send_file
import csv
import os
from datetime import datetime
import json

# Import project modules
from validator.openapi_validator import validate_request
from utils.feature_extractor import extract_features
from detector.anomaly_detector import detect_anomaly
from mitigation.response_engine import mitigation_action

app = Flask(__name__)

LOG_FILE = "logs/api_logs.csv"
EXTENDED_LOG_FILE = "logs/extended_logs.json"

# Create log directories if not exists
os.makedirs("logs", exist_ok=True)

# Create log file if not exists
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["method","endpoint","payload","headers"])

# Create extended log file if not exists
if not os.path.exists(EXTENDED_LOG_FILE):
    with open(EXTENDED_LOG_FILE, "w") as f:
        json.dump([], f)

# Create extended log file if not exists
if not os.path.exists(EXTENDED_LOG_FILE):
    with open(EXTENDED_LOG_FILE, "w") as f:
        json.dump([], f)


# -------- Dashboard Route --------
@app.route("/dashboard.html")
def dashboard():
    return send_file("dashboard.html", mimetype="text/html")


@app.route("/stats_monitor.html")
def stats_monitor():
    return send_file("stats_monitor.html", mimetype="text/html")


@app.route("/")
def index():
    return send_file("dashboard.html", mimetype="text/html")


# -------- API Gateway Route --------
@app.route("/login", methods=["POST"])
def login():

    path = request.path
    method = request.method

    # 1. OpenAPI Validation
    openapi_valid, openapi_msg = validate_request(path, method)

    # 2. Feature Extraction
    features = extract_features(request)

    # 3. AI Anomaly Detection
    is_anomaly, anomaly_score = detect_anomaly(features)

    # 4. Mitigation Decision
    decision = mitigation_action(openapi_valid, is_anomaly, anomaly_score)

    # 5. Log request (CSV format)
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(features)

    # 6. Store extended log (JSON format for dashboard)
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "method": method,
        "endpoint": path,
        "openapi_valid": openapi_valid,
        "openapi_msg": openapi_msg,
        "anomaly_score": round(float(anomaly_score), 3),
        "is_anomaly": bool(is_anomaly),
        "decision": decision
    }

    with open(EXTENDED_LOG_FILE, "r") as f:
        logs = json.load(f)
    logs.append(log_entry)
    # Keep only last 1000 logs
    logs = logs[-1000:]
    with open(EXTENDED_LOG_FILE, "w") as f:
        json.dump(logs, f)

    # 7. Response
    return jsonify({
        "endpoint": path,
        "method": method,
        "openapi_validation": openapi_msg,
        "features": features,
        "anomaly_detected": is_anomaly,
        "anomaly_score": round(float(anomaly_score), 3),
        "final_decision": decision
    })


# -------- API Endpoints for Dashboard --------
@app.route("/api/logs", methods=["GET"])
def get_logs():
    """Get all request logs"""
    try:
        limit = request.args.get('limit', 100, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        with open(EXTENDED_LOG_FILE, "r") as f:
            logs = json.load(f)
        
        # Return paginated results
        total = len(logs)
        paginated_logs = logs[offset:offset+limit]
        
        return jsonify({
            "success": True,
            "total": total,
            "logs": paginated_logs[::-1]  # Reverse to show newest first
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/logs/search", methods=["GET"])
def search_logs():
    """Search and filter logs"""
    try:
        query = request.args.get('query', '').lower()
        filter_type = request.args.get('filter', '').lower()  # 'anomaly', 'valid', 'invalid'
        limit = request.args.get('limit', 100, type=int)
        
        with open(EXTENDED_LOG_FILE, "r") as f:
            logs = json.load(f)
        
        # Filter by query (search endpoint/method)
        if query:
            logs = [log for log in logs if 
                    query in log.get('endpoint', '').lower() or 
                    query in log.get('method', '').lower()]
        
        # Filter by type
        if filter_type == 'anomaly':
            logs = [log for log in logs if log.get('is_anomaly', False)]
        elif filter_type == 'valid':
            logs = [log for log in logs if log.get('openapi_valid', False)]
        elif filter_type == 'invalid':
            logs = [log for log in logs if not log.get('openapi_valid', False)]
        
        return jsonify({
            "success": True,
            "total": len(logs),
            "logs": logs[:limit][::-1]  # Reverse to show newest first
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Get dashboard statistics"""
    try:
        with open(EXTENDED_LOG_FILE, "r") as f:
            logs = json.load(f)
        
        total_requests = len(logs)
        valid_requests = sum(1 for log in logs if log.get('openapi_valid', False))
        anomalies = sum(1 for log in logs if log.get('is_anomaly', False))
        blocked = sum(1 for log in logs if log.get('decision') == 'BLOCKED')
        
        # Method distribution
        methods = {}
        for log in logs:
            method = log.get('method', 'UNKNOWN')
            methods[method] = methods.get(method, 0) + 1
        
        # Anomaly score ranges
        score_ranges = {'0.0-0.2': 0, '0.2-0.4': 0, '0.4-0.6': 0, '0.6-0.8': 0, '0.8-1.0': 0}
        for log in logs:
            score = log.get('anomaly_score', 0)
            if score < 0.2:
                score_ranges['0.0-0.2'] += 1
            elif score < 0.4:
                score_ranges['0.2-0.4'] += 1
            elif score < 0.6:
                score_ranges['0.4-0.6'] += 1
            elif score < 0.8:
                score_ranges['0.6-0.8'] += 1
            else:
                score_ranges['0.8-1.0'] += 1
        
        validation_pass_rate = (valid_requests / total_requests * 100) if total_requests > 0 else 0
        
        return jsonify({
            "success": True,
            "total_requests": total_requests,
            "valid_requests": valid_requests,
            "validation_pass_rate": round(validation_pass_rate, 1),
            "anomalies_detected": anomalies,
            "blocked_requests": blocked,
            "methods": methods,
            "score_ranges": score_ranges
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# -------- Error Handlers (log invalid requests for dashboard) --------
@app.errorhandler(404)
def handle_404(e):
    path = request.path
    method = request.method

    # Skip logging Socket.IO requests (they're from dashboard polling)
    if path.startswith('/socket.io/'):
        return jsonify({"error": "Not found"}), 404

    openapi_valid = False
    openapi_msg = "Endpoint not found"
    anomaly_score = 1.0
    decision = 'BLOCKED'

    # Append to CSV (minimal feature row)
    try:
        with open(LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([method, path, 0, 0])
    except Exception:
        pass

    # Append to extended logs
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "method": method,
        "endpoint": path,
        "openapi_valid": openapi_valid,
        "openapi_msg": openapi_msg,
        "anomaly_score": round(float(anomaly_score), 3),
        "is_anomaly": True,
        "decision": decision
    }
    try:
        with open(EXTENDED_LOG_FILE, "r") as f:
            logs = json.load(f)
    except Exception:
        logs = []
    logs.append(log_entry)
    logs = logs[-1000:]
    try:
        with open(EXTENDED_LOG_FILE, "w") as f:
            json.dump(logs, f)
    except Exception:
        pass

    return jsonify({
        "success": False,
        "error": "Endpoint not found",
        "decision": decision
    }), 404


@app.errorhandler(405)
def handle_405(e):
    path = request.path
    method = request.method

    openapi_valid = False
    openapi_msg = "Method not allowed"
    anomaly_score = 1.0
    decision = 'BLOCKED'

    # Append to CSV (minimal feature row)
    try:
        with open(LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([method, path, 0, 0])
    except Exception:
        pass

    # Append to extended logs
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "method": method,
        "endpoint": path,
        "openapi_valid": openapi_valid,
        "openapi_msg": openapi_msg,
        "anomaly_score": round(float(anomaly_score), 3),
        "is_anomaly": True,
        "decision": decision
    }
    try:
        with open(EXTENDED_LOG_FILE, "r") as f:
            logs = json.load(f)
    except Exception:
        logs = []
    logs.append(log_entry)
    logs = logs[-1000:]
    try:
        with open(EXTENDED_LOG_FILE, "w") as f:
            json.dump(logs, f)
    except Exception:
        pass

    return jsonify({
        "success": False,
        "error": "Method not allowed",
        "decision": decision
    }), 405


# -------- Server Run --------
if __name__ == "__main__":
    print("\n" + "="*60)
    print("APIShieldX - Security Gateway Starting...")
    print("="*60)
    print("\nServer running on: http://0.0.0.0:5000")
    print("Dashboard available at: http://localhost:5000/dashboard.html")
    print("\nPress Ctrl+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
