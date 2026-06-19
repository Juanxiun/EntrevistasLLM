from datetime import datetime
from pydantic import BaseModel
from typing import Any, Dict, List, Optional


class Report(BaseModel):
    created_at: datetime
    candidate_profile: Dict[str, Any]
    questions: Optional[List[Dict[str, Any]]] = []
    evaluation: Dict[str, Any]
    filename: Optional[str] = None
