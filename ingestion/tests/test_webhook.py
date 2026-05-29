import urllib.request
import urllib.parse
import json
import hmac
import hashlib
import uuid
import os

# Load variables from .env
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if "=" in line and not line.startswith("#"):
                    key, val = line.strip().split("=", 1)
                    os.environ[key] = val

load_env()
SECRET = os.environ.get("GITHUB_WEBHOOK_SECRET", "your_super_secret_here")
WEBHOOK_URL = os.environ.get("WEBHOOK_PROXY_URL", "http://localhost:8000/webhook/github")

def send_mock_webhook(event_type="pull_request", action="opened"):
    # Mock GitHub Webhook Payload
    payload = {
        "action": action,
        "repository": {
            "full_name": "adityarajsingh/mock-repo",
            "name": "mock-repo",
            "owner": {
                "login": "adityarajsingh"
            }
        },
        "pull_request": {
            "number": 1,
            "title": "Test PR",
            "state": "open"
        }
    }
    
    # Convert payload to bytes exactly as it will be sent
    body_bytes = json.dumps(payload).encode("utf-8")
    
    # Calculate HMAC SHA-256 Signature
    mac = hmac.new(SECRET.encode("utf-8"), msg=body_bytes, digestmod=hashlib.sha256)
    signature = f"sha256={mac.hexdigest()}"
    
    # Generate a random Delivery ID
    delivery_id = str(uuid.uuid4())
    
    # Prepare Headers
    headers = {
        "Content-Type": "application/json",
        "X-GitHub-Event": event_type,
        "X-GitHub-Delivery": delivery_id,
        "X-Hub-Signature-256": signature,
        "User-Agent": "GitHub-Hookshot/mock"
    }
    
    # Create and send Request
    req = urllib.request.Request(WEBHOOK_URL, data=body_bytes, headers=headers, method="POST")
    
    try:
        print(f"Sending mock '{event_type}' event to {WEBHOOK_URL}...")
        print(f"Delivery ID: {delivery_id}")
        print(f"Signature: {signature}")
        
        with urllib.request.urlopen(req) as response:
            status = response.getcode()
            resp_body = response.read().decode("utf-8")
            print(f"\n✅ Success! Server responded with status {status}")
            print(f"Response: {resp_body}")
            
    except urllib.error.HTTPError as e:
        resp_body = e.read().decode("utf-8")
        print(f"\n❌ HTTP Error! Status {e.code}")
        print(f"Response: {resp_body}")
    except Exception as e:
        print(f"\n❌ Connection Error: {str(e)}")
        print("Make sure your FastAPI server is running (docker compose up -d)")

if __name__ == "__main__":
    send_mock_webhook()
