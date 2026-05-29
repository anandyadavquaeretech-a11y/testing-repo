from pydantic import BaseModel
from typing import Any, Dict, Optional

class QueueMessage(BaseModel):
    event_id: str
    event_type: str
    repository: str
