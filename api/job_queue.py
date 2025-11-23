import redis
import json

class JobQueue:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.queue_key = "job_queue"
        self.processing_key = "job_processing"
    
    def enqueue_job(self, job_data: dict):
        """Add job to the queue"""
        self.redis.lpush(self.queue_key, json.dumps(job_data))
    
    def dequeue_job(self) -> dict:
        """Get next job from queue (blocking)"""
        result = self.redis.brpoplpush(self.queue_key, self.processing_key, timeout=5)
        if result:
            return json.loads(result)
        return None
    
    def mark_job_complete(self, job_data: dict):
        """Remove job from processing list"""
        self.redis.lrem(self.processing_key, 1, json.dumps(job_data))
    
    def get_queue_size(self) -> int:
        """Get number of jobs in queue"""
        return self.redis.llen(self.queue_key)
    
    def remove_job(self, job_id: str):
        """Remove job from queue"""
        # This is a simple implementation - in production, you'd want more robust job removal
        pass
    
    def acquire_lock(self, job_id: str, worker_id: str, timeout: int = 300) -> bool:
        """Acquire distributed lock for job execution"""
        lock_key = f"lock:{job_id}"
        return self.redis.set(lock_key, worker_id, nx=True, ex=timeout)
    
    def release_lock(self, job_id: str):
        """Release distributed lock"""
        lock_key = f"lock:{job_id}"
        self.redis.delete(lock_key)


