from sqlalchemy import Column, String, Integer, DateTime, Text, Float, Enum as SQLEnum
from sqlalchemy.sql import func
from database import Base
import enum

class JobStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"

class Job(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    script_name = Column(String, nullable=False)
    script_path = Column(String, nullable=False)
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING, index=True)
    timeout = Column(Integer, default=300)
    
    # Execution details
    worker_id = Column(String, nullable=True)
    output = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    logs = Column(Text, nullable=True)
    exit_code = Column(Integer, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    duration = Column(Float, nullable=True)  # in seconds


