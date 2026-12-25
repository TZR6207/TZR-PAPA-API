
import os
import requests

PROVIDER_URL = os.getenv("LIKE_PROVIDER_URL", "").strip()
PROVIDER_KEY = os.getenv("LIKE_PROVIDER_API_KEY", "").strip()

def provider_status():
    return {
        "configured": bool(PROVIDER_URL and PROVIDER_KEY),
        "message": (
            "Provider configured"
            if PROVIDER_URL and PROVIDER_KEY
            else "Waiting for authorized provider credentials"
        )
    }

def send_like(uid, region):
    if not PROVIDER_URL or not PROVIDER_KEY:
        return {
            "status": "error",
            "message": "Like provider is not configured"
        }, 503

    if region not in ("ind", "bd"):
        return {
            "status": "error",
            "message": "Unsupported region"
        }, 400

    if not uid.isdigit() or not 8 <= len(uid) <= 12:
        return {
            "status": "error",
            "message": "Invalid UID"
        }, 400

    # Provider-specific request is intentionally not guessed.
    # Add it only after receiving the provider's official API docs.
    return {
        "status": "error",
        "message": "Provider request format is not configured"
    }, 501
