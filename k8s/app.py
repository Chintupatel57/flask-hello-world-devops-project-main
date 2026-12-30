import os
import time
from flask import Flask, jsonify, request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQ_COUNT = Counter(
    "flask_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQ_LATENCY = Histogram(
    "flask_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
)

@app.before_request
def _start_timer():
    request._t0 = time.time()

@app.after_request
def _record_metrics(response):
    elapsed = time.time() - getattr(request, "_t0", time.time())
    REQ_COUNT.labels(request.method, request.path, response.status_code).inc()
    REQ_LATENCY.labels(request.path).observe(elapsed)
    return response

@app.route("/")
def hello():
    return "Hello world!!!\n"

@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"}), 200

@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
3.3 Dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]