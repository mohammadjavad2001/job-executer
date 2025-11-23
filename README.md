# Distributed Job Execution Platform

A complete distributed system for executing Python scripts as jobs across multiple workers with Redis-backed task queue and PostgreSQL job store.

## 🌟 Features

- **Job Submission API** - FastAPI-based REST API for job management
- **Redis Task Queue** - Reliable job distribution with BRPOPLPUSH
- **PostgreSQL Job Store** - Complete job metadata, results, and logs
- **Distributed Workers** - Multiple workers for parallel job execution
- **Rate Limiting** - Per-user job submission limits
- **Distributed Locking** - Prevents duplicate job execution
- **Concurrent Limits** - Controls parallel execution per user
- **Timeout Handling** - Configurable job execution timeouts
- **Error Handling** - Comprehensive error tracking and reporting
- **Management UIs** - PgAdmin and Redis Commander included

## 📁 Project Structure

```
PROJECT-TASK/
├── docker-compose.yml          # Docker services configuration
├── .env                         # Environment variables
├── README.md                    # This file
│
├── api/                         # FastAPI Service
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                  # API endpoints
│   ├── database.py              # Database connection
│   ├── models.py                # SQLAlchemy models
│   ├── schemas.py               # Pydantic schemas
│   ├── rate_limiter.py          # Rate limiting logic
│   └── job_queue.py             # Redis queue operations
│
├── worker/                      # Worker Service
│   ├── Dockerfile
│   ├── requirements.txt
│   └── worker.py                # Job execution logic
│
└── example_jobs/                # Example Python scripts
    ├── hello_world.py
    ├── data_processing.py
    ├── long_running.py
    ├── error_job.py
    ├── timeout_job.py
    └── fibonacci.py
```

## 🚀 Quick Start

### Prerequisites

- Docker Desktop installed
- Docker Compose installed
- 8GB+ RAM available

### 1. Start the Platform

```bash
# Build and start all services
docker-compose up -d --build

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f api
docker-compose logs -f worker-1
```

### 2. Verify Services are Running

Access the following URLs:

- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health
- **PgAdmin** (Database UI): http://localhost:5050
  - Email: admin@admin.com
  - Password: admin
- **Redis Commander**: http://localhost:8081

## 📝 Usage Examples

### Using curl

```bash
# Submit a job
curl -X POST "http://localhost:8000/jobs/submit?user_id=user123&timeout=60" \
  -H "Content-Type: multipart/form-data" \
  -F "script=@example_jobs/hello_world.py"

# Response: {"id":"abc-123-def","user_id":"user123","status":"pending",...}

# Check job status
curl "http://localhost:8000/jobs/abc-123-def"

# Get job output
curl "http://localhost:8000/jobs/abc-123-def/output"

# Get job logs
curl "http://localhost:8000/jobs/abc-123-def/logs"

# List user's jobs
curl "http://localhost:8000/users/user123/jobs"

# Get platform statistics
curl "http://localhost:8000/stats"

# Cancel a job
curl -X DELETE "http://localhost:8000/jobs/abc-123-def"
```

### Using Python

```python
import requests
import time

API_URL = "http://localhost:8000"

# Submit a job
with open("example_jobs/hello_world.py", "rb") as f:
    response = requests.post(
        f"{API_URL}/jobs/submit",
        params={"user_id": "user123", "timeout": 60},
        files={"script": f}
    )
    job = response.json()
    job_id = job["id"]
    print(f"Job submitted: {job_id}")

# Poll for completion
while True:
    response = requests.get(f"{API_URL}/jobs/{job_id}")
    job = response.json()
    status = job["status"]
    print(f"Status: {status}")
    
    if status in ["completed", "failed", "timeout", "cancelled"]:
        break
    
    time.sleep(2)

# Get output
response = requests.get(f"{API_URL}/jobs/{job_id}/output")
output = response.json()
print(f"\nOutput:\n{output['output']}")
print(f"Duration: {output['duration']}s")
```

### Using PowerShell

```powershell
# Submit a job
$form = @{
    script = Get-Item -Path "example_jobs\hello_world.py"
}
$response = Invoke-RestMethod -Uri "http://localhost:8000/jobs/submit?user_id=user123&timeout=60" -Method Post -Form $form
$jobId = $response.id
Write-Host "Job ID: $jobId"

# Check status
$status = Invoke-RestMethod -Uri "http://localhost:8000/jobs/$jobId"
Write-Host "Status: $($status.status)"

# Get output
$output = Invoke-RestMethod -Uri "http://localhost:8000/jobs/$jobId/output"
Write-Host $output.output
```

## 🔧 Configuration

Edit `.env` file to customize:

```env
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/jobdb
REDIS_URL=redis://redis:6379
SECRET_KEY=change-this-in-production
MAX_JOBS_PER_USER=10          # Max jobs per user per hour
MAX_CONCURRENT_JOBS=5         # Max concurrent jobs per user
JOB_TIMEOUT=300               # Default timeout in seconds
```

## 📊 Monitoring & Management

### View Worker Status

```bash
# View worker logs
docker-compose logs -f worker-1 worker-2 worker-3

# Check queue size
curl http://localhost:8000/stats
```

### Scale Workers

```bash
# Scale to 5 workers
docker-compose up -d --scale worker=5

# Scale to 10 workers
docker-compose up -d --scale worker=10
```

### Database Access (PgAdmin)

1. Open http://localhost:5050
2. Login with admin@admin.com / admin
3. Add new server:
   - Name: Job Database
   - Host: postgres
   - Port: 5432
   - Database: jobdb
   - Username: postgres
   - Password: postgres

### Redis Access (Redis Commander)

1. Open http://localhost:8081
2. Browse keys, monitor queue size
3. View job queue and processing queue

## 🎯 Job Status Flow

```
PENDING → RUNNING → COMPLETED
                  → FAILED
                  → TIMEOUT
                  → CANCELLED
```

## 🔒 Rate Limiting & Concurrency

- **Rate Limit**: Max 10 jobs per user per hour (configurable)
- **Concurrent Limit**: Max 5 running jobs per user (configurable)
- **Distributed Locks**: Prevents duplicate execution using Redis
- **Job Timeout**: Configurable per-job timeout (default 300s)

## 🧪 Testing

Test different scenarios with provided example jobs:

```bash
# Normal execution
curl -X POST "http://localhost:8000/jobs/submit?user_id=test&timeout=60" \
  -F "script=@example_jobs/hello_world.py"

# Data processing
curl -X POST "http://localhost:8000/jobs/submit?user_id=test&timeout=60" \
  -F "script=@example_jobs/data_processing.py"

# Long running job
curl -X POST "http://localhost:8000/jobs/submit?user_id=test&timeout=60" \
  -F "script=@example_jobs/long_running.py"

# Test timeout (submit with 10s timeout)
curl -X POST "http://localhost:8000/jobs/submit?user_id=test&timeout=10" \
  -F "script=@example_jobs/timeout_job.py"

# Test error handling
curl -X POST "http://localhost:8000/jobs/submit?user_id=test&timeout=60" \
  -F "script=@example_jobs/error_job.py"

# Test rate limiting (submit 11 jobs quickly)
for i in {1..11}; do
  curl -X POST "http://localhost:8000/jobs/submit?user_id=ratelimit_test&timeout=60" \
    -F "script=@example_jobs/hello_world.py"
done
```

## 🛠️ Development

### API Development

```bash
# Install dependencies locally
cd api
pip install -r requirements.txt

# Run API locally (requires PostgreSQL and Redis)
uvicorn main:app --reload
```

### Worker Development

```bash
# Install dependencies locally
cd worker
pip install -r requirements.txt

# Run worker locally (requires PostgreSQL and Redis)
python worker.py
```

## 📈 Architecture

### Components

1. **FastAPI API** - REST API for job submission and management
2. **PostgreSQL** - Persistent storage for job metadata and results
3. **Redis** - Task queue and distributed locking
4. **Workers** - Execute jobs in isolated processes
5. **Nginx** - Reverse proxy (optional, for production)

### Data Flow

```
User → API → Redis Queue → Worker → Execute Script → Update DB → User
          ↓                    ↓
      PostgreSQL           Rate Limiter
```

### Job Execution Flow

1. User submits Python script via API
2. API validates and stores job in PostgreSQL
3. Job added to Redis queue
4. Worker pulls job from queue (BRPOPLPUSH)
5. Worker acquires distributed lock
6. Worker executes script with timeout
7. Worker updates job status and results
8. Worker releases lock and moves to next job

## 🔍 Troubleshooting

### Services won't start

```bash
# Check logs
docker-compose logs

# Restart services
docker-compose down
docker-compose up -d --build
```

### Jobs stuck in pending

```bash
# Check worker logs
docker-compose logs worker-1

# Check queue size
curl http://localhost:8000/stats

# Restart workers
docker-compose restart worker-1 worker-2 worker-3
```

### Database connection errors

```bash
# Check PostgreSQL
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

## 🧹 Cleanup

```bash
# Stop all services
docker-compose down

# Remove volumes (deletes all data)
docker-compose down -v

# Remove images
docker-compose down --rmi all
```

## 📚 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Platform information |
| GET | `/health` | Health check |
| GET | `/docs` | API documentation |
| POST | `/jobs/submit` | Submit a new job |
| GET | `/jobs/{job_id}` | Get job status |
| GET | `/jobs/{job_id}/output` | Get job output |
| GET | `/jobs/{job_id}/logs` | Get job logs |
| GET | `/users/{user_id}/jobs` | List user's jobs |
| DELETE | `/jobs/{job_id}` | Cancel a job |
| GET | `/stats` | Platform statistics |

## 🤝 Contributing

This is a demonstration project. Feel free to extend it with:

- Authentication and authorization
- Job prioritization
- Scheduled jobs
- Job dependencies
- Web UI for job management
- Metrics and monitoring (Prometheus/Grafana)
- Job result notifications (webhooks, email)

## 📄 License

MIT License - Free to use and modify

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Redis Documentation](https://redis.io/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

---

**Built with ❤️ using FastAPI, Redis, PostgreSQL, and Docker**


