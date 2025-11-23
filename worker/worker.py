import os
import sys
import time
import subprocess
import json
import redis
import signal
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Redis setup
REDIS_URL = os.getenv("REDIS_URL")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

WORKER_ID = os.getenv("WORKER_ID", "worker-1")
JOB_TIMEOUT = int(os.getenv("JOB_TIMEOUT", 300))
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", 2))

# Job queue keys
QUEUE_KEY = "job_queue"
PROCESSING_KEY = "job_processing"

class TimeoutError(Exception):
    pass

def timeout_handler(signum, frame):
    raise TimeoutError("Job execution timeout")

@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def acquire_job_lock(job_id: str) -> bool:
    """Acquire distributed lock for job"""
    lock_key = f"lock:{job_id}"
    return redis_client.set(lock_key, WORKER_ID, nx=True, ex=JOB_TIMEOUT + 60)

def release_job_lock(job_id: str):
    """Release job lock"""
    lock_key = f"lock:{job_id}"
    redis_client.delete(lock_key)

def update_job_status(db, job_id: str, status: str, **kwargs):
    """Update job status in database"""
    # Add api to path
    sys.path.insert(0, '/app/api')
    from models import Job, JobStatus
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if job:
        job.status = JobStatus(status)
        for key, value in kwargs.items():
            setattr(job, key, value)
        db.commit()

def decrement_user_concurrent_jobs(user_id: str):
    """Decrement user's concurrent jobs counter"""
    key = f"concurrent:{user_id}"
    count = redis_client.get(key)
    if count and int(count) > 0:
        redis_client.decr(key)

def execute_job(job_data: dict):
    """Execute a job"""
    job_id = job_data["job_id"]
    user_id = job_data["user_id"]
    script_path = job_data["script_path"]
    timeout = job_data.get("timeout", JOB_TIMEOUT)
    
    print(f"[{WORKER_ID}] Executing job {job_id}")
    
    # Acquire lock to prevent duplicate execution
    if not acquire_job_lock(job_id):
        print(f"[{WORKER_ID}] Job {job_id} is already being processed")
        return
    
    try:
        with get_db() as db:
            # Update job status to RUNNING
            start_time = datetime.utcnow()
            update_job_status(
                db, job_id, "running",
                worker_id=WORKER_ID,
                started_at=start_time
            )
            
            # Execute the Python script
            try:
                result = subprocess.run(
                    [sys.executable, script_path],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd="/app/jobs"
                )
                
                end_time = datetime.utcnow()
                duration = (end_time - start_time).total_seconds()
                
                # Update job with results
                status_value = "completed" if result.returncode == 0 else "failed"
                update_job_status(
                    db, job_id, status_value,
                    output=result.stdout,
                    error=result.stderr if result.stderr else None,
                    exit_code=result.returncode,
                    completed_at=end_time,
                    duration=duration,
                    logs=f"Executed by {WORKER_ID}\nExit code: {result.returncode}\nDuration: {duration:.2f}s"
                )
                
                print(f"[{WORKER_ID}] Job {job_id} completed with exit code {result.returncode} in {duration:.2f}s")
                
            except subprocess.TimeoutExpired:
                end_time = datetime.utcnow()
                duration = (end_time - start_time).total_seconds()
                
                update_job_status(
                    db, job_id, "timeout",
                    error=f"Job exceeded timeout of {timeout} seconds",
                    exit_code=-1,
                    completed_at=end_time,
                    duration=duration,
                    logs=f"Timeout by {WORKER_ID} after {timeout}s"
                )
                
                print(f"[{WORKER_ID}] Job {job_id} timed out after {timeout}s")
                
            except Exception as e:
                end_time = datetime.utcnow()
                duration = (end_time - start_time).total_seconds()
                
                update_job_status(
                    db, job_id, "failed",
                    error=str(e),
                    exit_code=-1,
                    completed_at=end_time,
                    duration=duration,
                    logs=f"Error by {WORKER_ID}: {str(e)}"
                )
                
                print(f"[{WORKER_ID}] Job {job_id} failed: {str(e)}")
            
            # Decrement user's concurrent jobs counter
            decrement_user_concurrent_jobs(user_id)
            
    finally:
        release_job_lock(job_id)
        # Remove job from processing queue
        redis_client.lrem(PROCESSING_KEY, 1, json.dumps(job_data))

def worker_loop():
    """Main worker loop"""
    print(f"[{WORKER_ID}] Worker started, polling for jobs...")
    print(f"[{WORKER_ID}] Configuration: timeout={JOB_TIMEOUT}s, poll_interval={POLL_INTERVAL}s")
    
    while True:
        try:
            # Block until job is available (with timeout)
            result = redis_client.brpoplpush(QUEUE_KEY, PROCESSING_KEY, timeout=POLL_INTERVAL)
            
            if result:
                job_data = json.loads(result)
                print(f"[{WORKER_ID}] Picked up job: {job_data['job_id']}")
                execute_job(job_data)
            else:
                # No jobs available
                pass
                
        except KeyboardInterrupt:
            print(f"\n[{WORKER_ID}] Worker shutting down...")
            break
        except Exception as e:
            print(f"[{WORKER_ID}] Error in worker loop: {str(e)}")
            time.sleep(5)

if __name__ == "__main__":
    # Wait for API to be ready
    print(f"[{WORKER_ID}] Waiting for services to be ready...")
    time.sleep(5)
    
    # Start worker
    worker_loop()


