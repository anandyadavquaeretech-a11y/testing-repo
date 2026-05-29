import hmac
import hashlib
from fastapi import Request, HTTPException
from .config import settings

async def verify_github_signature(request: Request):
    """
    Verify the X-Hub-Signature-256 header using the webhook secret.
    """
    signature_header = request.headers.get("X-Hub-Signature-256")
    if not signature_header:
        raise HTTPException(status_code=401, detail="X-Hub-Signature-256 header is missing")

    # Read body
    body = await request.body()
    
    # Calculate expected signature
    mac = hmac.new(settings.github_webhook_secret.encode('utf-8'), msg=body, digestmod=hashlib.sha256)
    expected_signature = "sha256=" + mac.hexdigest()
    
    if not hmac.compare_digest(expected_signature, signature_header):
        raise HTTPException(status_code=401, detail="Invalid signature")
