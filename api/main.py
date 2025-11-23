from fastapi import FastAPI, HTTPException, Depends, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import redis
import json
import uuid
import os
from datetime import datetime, timedelta

from database import engine, SessionLocal, Base
from models import Job, JobStatus
from schemas import JobCreate, JobResponse, JobStatusUpdate
from rate_limiter import RateLimiter
from job_queue import JobQueue

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Distributed Job Execution Platform",
    description="Submit and execute Python scripts in a distributed manner",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis connection
redis_client = redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379"),
    decode_responses=True
)

# Initialize services
rate_limiter = RateLimiter(redis_client)
job_queue = JobQueue(redis_client)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
async def root():
    return {
        "message": "Distributed Job Execution Platform",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "submit_job": "/jobs/submit",
            "job_status": "/jobs/{job_id}",
            "job_output": "/jobs/{job_id}/output",
            "user_jobs": "/users/{user_id}/jobs"
        }
    }

@app.get("/health")
async def health_check():
    try:
        redis_client.ping()
        redis_status = "connected"
    except:
        redis_status = "disconnected"
    
    return {
        "status": "healthy",
        "redis": redis_status,
        "queue_size": job_queue.get_queue_size()
    }

@app.post("/jobs/submit", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def submit_job(
    user_id: str,
    script: UploadFile = File(...),
    timeout: Optional[int] = 300,
    db: Session = Depends(get_db)
):
    """
    Submit a Python script job for execution
    """
    # Rate limiting check
    if not rate_limiter.check_user_rate_limit(user_id):
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Max {os.getenv('MAX_JOBS_PER_USER', 10)} jobs per user per hour"
        )
    
    # Check concurrent jobs limit
    if not rate_limiter.check_concurrent_limit(user_id):
        raise HTTPException(
            status_code=429,
            detail=f"Too many concurrent jobs. Max {os.getenv('MAX_CONCURRENT_JOBS', 5)} concurrent jobs"
        )
    
    # Validate script file
    if not script.filename.endswith('.py'):
        raise HTTPException(status_code=400, detail="Only Python (.py) files are allowed")
    
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # Save script file
    jobs_dir = "/app/jobs"
    os.makedirs(jobs_dir, exist_ok=True)
    script_path = os.path.join(jobs_dir, f"{job_id}.py")
    
    content = await script.read()
    with open(script_path, "wb") as f:
        f.write(content)
    
    # Create job in database
    db_job = Job(
        id=job_id,
        user_id=user_id,
        script_name=script.filename,
        script_path=script_path,
        status=JobStatus.PENDING,
        timeout=timeout,
        created_at=datetime.utcnow()
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    # Add job to Redis queue
    job_data = {
        "job_id": job_id,
        "user_id": user_id,
        "script_path": script_path,
        "timeout": timeout,
        "submitted_at": datetime.utcnow().isoformat()
    }
    job_queue.enqueue_job(job_data)
    
    # Increment user's active jobs counter
    rate_limiter.increment_concurrent_jobs(user_id)
    
    return db_job

@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """
    Get job status and metadata
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.get("/jobs/{job_id}/output")
async def get_job_output(job_id: str, db: Session = Depends(get_db)):
    """
    Get job output/result
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.id,
        "status": job.status,
        "output": job.output,
        "error": job.error,
        "exit_code": job.exit_code,
        "started_at": job.started_at,
        "completed_at": job.completed_at,
        "duration": job.duration
    }

@app.get("/jobs/{job_id}/logs")
async def get_job_logs(job_id: str, db: Session = Depends(get_db)):
    """
    Get job execution logs
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.id,
        "logs": job.logs or "No logs available"
    }

@app.get("/users/{user_id}/jobs", response_model=List[JobResponse])
async def get_user_jobs(
    user_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get all jobs for a specific user
    """
    jobs = db.query(Job).filter(Job.user_id == user_id).order_by(Job.created_at.desc()).offset(skip).limit(limit).all()
    return jobs

@app.delete("/jobs/{job_id}")
async def cancel_job(job_id: str, db: Session = Depends(get_db)):
    """
    Cancel a pending or running job
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
        raise HTTPException(status_code=400, detail=f"Cannot cancel job in {job.status} state")
    
    # Mark as cancelled in DB
    job.status = JobStatus.CANCELLED
    job.completed_at = datetime.utcnow()
    db.commit()
    
    # Remove from queue if pending
    job_queue.remove_job(job_id)
    
    return {"message": "Job cancelled successfully", "job_id": job_id}

@app.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """
    Get platform statistics
    """
    total_jobs = db.query(Job).count()
    pending_jobs = db.query(Job).filter(Job.status == JobStatus.PENDING).count()
    running_jobs = db.query(Job).filter(Job.status == JobStatus.RUNNING).count()
    completed_jobs = db.query(Job).filter(Job.status == JobStatus.COMPLETED).count()
    failed_jobs = db.query(Job).filter(Job.status == JobStatus.FAILED).count()
    
    return {
        "total_jobs": total_jobs,
        "pending_jobs": pending_jobs,
        "running_jobs": running_jobs,
        "completed_jobs": completed_jobs,
        "failed_jobs": failed_jobs,
        "queue_size": job_queue.get_queue_size()
    }


