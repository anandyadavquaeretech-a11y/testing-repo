from fastapi import FastAPI, Request, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Dict, Any
import logging
import uuid

from .database import engine, Base, get_db
from .models import Repository, Event
from .rabbitmq import publish_event
from .utils import verify_github_signature
from .schemas import QueueMessage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Rabbit Ingestion Service V1")

@app.post("/webhook/github")
async def github_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    # 1. Verify signature
    await verify_github_signature(request)
    
    event_type = request.headers.get("X-GitHub-Event")
    delivery_id = request.headers.get("X-GitHub-Delivery")
    
    if not event_type or not delivery_id:
        raise HTTPException(status_code=400, detail="Missing required headers")
        
    # Supported event types
    if event_type not in ["pull_request", "issues", "release"]:
        # Requirement: Ignore everything else for V1
        return {"status": "ignored", "reason": "unsupported_event_type"}
        
    payload = await request.json()
    action = payload.get("action", "")
    
    repo_data = payload.get("repository")
    if not repo_data:
        return {"status": "ignored", "reason": "missing_repository_info"}
        
    repo_full_name = repo_data.get("full_name")
    if not repo_full_name:
        return {"status": "ignored", "reason": "missing_repository_full_name"}
        
    # Idempotency check: Reject duplicates
    try:
        delivery_uuid = uuid.UUID(delivery_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid X-GitHub-Delivery UUID format")
        
    existing_event = db.query(Event).filter(Event.id == delivery_uuid).first()
    if existing_event:
        if existing_event.status in ["QUEUED", "PROCESSING", "DONE"]:
            logger.info(f"Duplicate event ignored: {delivery_id}")
            return {"status": "duplicate_ignored"}
        elif existing_event.status in ["PENDING", "FAILED"]:
            # Try to publish again
            try:
                queue_msg = QueueMessage(
                    event_id=str(existing_event.id),
                    event_type=event_type,
                    repository=repo_full_name
                )
                publish_event(event_type, action, queue_msg.model_dump())
                existing_event.status = "QUEUED"
                db.commit()
                return {"status": "success", "event_id": delivery_id}
            except Exception as e:
                db.rollback()
                logger.error(f"Failed to publish retry event: {str(e)}")
                raise HTTPException(status_code=500, detail="Failed to publish to queue")
                
    # Upsert Repository
    repository = db.query(Repository).filter(Repository.name == repo_full_name).first()
    if not repository:
        repository = Repository(name=repo_full_name, provider="github")
        db.add(repository)
        db.flush() # flush to get repository.id
        
    # Create Event Envelope
    new_event = Event(
        id=delivery_uuid,
        repo_id=repository.id,
        source="github",
        event_type=event_type,
        action=action,
        payload=payload,
        status="PENDING"
    )
    db.add(new_event)
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        # In case of race condition
        return {"status": "duplicate_ignored"}
    except Exception as e:
        db.rollback()
        logger.error(f"Database write failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Database write failed")
        
    # Publish to queue
    try:
        queue_msg = QueueMessage(
            event_id=str(new_event.id),
            event_type=event_type,
            repository=repo_full_name
        )
        publish_event(event_type, action, queue_msg.model_dump())
        
        # Mark as QUEUED
        new_event.status = "QUEUED"
        db.commit()
        
        logger.info(f"Event {delivery_id} stored and published to queue.")
        return {"status": "success", "event_id": delivery_id}
        
    except Exception as e:
        logger.error(f"Queue publish failed for event {delivery_id}: {str(e)}")
        # Requirement: Store event, Mark status as PENDING, Return 500
        # It's already PENDING in DB, so we just return 500
        raise HTTPException(status_code=500, detail="Queue publish failed")

@app.get("/health")
def health_check():
    return {"status": "ok"}
