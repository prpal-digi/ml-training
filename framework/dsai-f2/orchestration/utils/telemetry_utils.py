
# Lightweight telemetry helper (placeholder for OpenTelemetry)
import json
import requests
import os

TELEMETRY_ENDPOINT = os.environ.get('TELEMETRY_ENDPOINT', None)

def send_violation(event, details):
    payload = {
        'correlation_id': getattr(event, 'correlation_id', None),
        'user_id': getattr(event, 'user_id', None),
        'violation': details
    }
    # In prod, send via OTLP/OTEL; here we optionally POST to an endpoint
    if TELEMETRY_ENDPOINT:
        try:
            requests.post(TELEMETRY_ENDPOINT, json=payload, timeout=2.0)
        except Exception:
            pass
    else:
        # fallback to console
        print('[TELEMETRY] Violation:', json.dumps(payload))
