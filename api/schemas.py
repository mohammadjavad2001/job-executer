from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from models import JobStatus

class JobCreate(BaseModel):
    user_id: str
    script_name: str
    timeout: Optional[int] = 300

class JobResponse(BaseModel):
    id: str
    user_id: str
    script_name: str
    status: JobStatus
    timeout: int
    worker_id: Optional[str] = None
    output: Optional[str] = None
    error: Optional[str] = None
    exit_code: Optional[int] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration: Optional[float] = None
    
    class Config:
        from_attributes = True

class JobStatusUpdate(BaseModel):
    status: JobStatus
    output: Optional[str] = None
    error: Optional[str] = None
    exit_code: Optional[int] = None


