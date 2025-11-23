import redis
import os
from datetime import timedelta

class RateLimiter:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.max_jobs_per_user = int(os.getenv("MAX_JOBS_PER_USER", 10))
        self.max_concurrent_jobs = int(os.getenv("MAX_CONCURRENT_JOBS", 5))
        self.rate_limit_window = 3600  # 1 hour
    
    def check_user_rate_limit(self, user_id: str) -> bool:
        """Check if user has exceeded job submission rate limit"""
        key = f"rate_limit:{user_id}"
        count = self.redis.get(key)
        
        if count and int(count) >= self.max_jobs_per_user:
            return False
        
        # Increment counter
        pipe = self.redis.pipeline()
        pipe.incr(key)
        pipe.expire(key, self.rate_limit_window)
        pipe.execute()
        
        return True
    
    def check_concurrent_limit(self, user_id: str) -> bool:
        """Check if user has too many concurrent running jobs"""
        key = f"concurrent:{user_id}"
        count = self.redis.get(key)
        
        if count and int(count) >= self.max_concurrent_jobs:
            return False
        
        return True
    
    def increment_concurrent_jobs(self, user_id: str):
        """Increment user's concurrent jobs counter"""
        key = f"concurrent:{user_id}"
        self.redis.incr(key)
    
    def decrement_concurrent_jobs(self, user_id: str):
        """Decrement user's concurrent jobs counter"""
        key = f"concurrent:{user_id}"
        count = self.redis.get(key)
        if count and int(count) > 0:
            self.redis.decr(key)


