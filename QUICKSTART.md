# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Start the Platform

**On Windows (PowerShell):**
```powershell
.\start.ps1
```

**On Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

**Or manually:**
```bash
docker-compose up -d --build
```

### Step 2: Wait for Services (30-60 seconds)

Check health:
```bash
curl http://localhost:8000/health
```

### Step 3: Submit Your First Job

**Using curl:**
```bash
curl -X POST "http://localhost:8000/jobs/submit?user_id=myuser&timeout=60" \
  -F "script=@example_jobs/hello_world.py"
```

**Using PowerShell:**
```powershell
$form = @{ script = Get-Item -Path "example_jobs\hello_world.py" }
$response = Invoke-RestMethod -Uri "http://localhost:8000/jobs/submit?user_id=myuser&timeout=60" -Method Post -Form $form
$response
```

**Using Python:**
```bash
python test_client.py example_jobs/hello_world.py
```

### Step 4: Check Job Status

Replace `JOB_ID` with your actual job ID:

```bash
curl http://localhost:8000/jobs/JOB_ID
```

### Step 5: Get Job Output

```bash
curl http://localhost:8000/jobs/JOB_ID/output
```

## 📊 View Management UIs

- **API Documentation**: http://localhost:8000/docs
- **PgAdmin** (Database): http://localhost:5050
  - Login: admin@admin.com / admin
- **Redis Commander**: http://localhost:8081

## 🧪 Try Example Jobs

```bash
# Simple hello world
python test_client.py example_jobs/hello_world.py

# Data processing
python test_client.py example_jobs/data_processing.py

# Fibonacci calculation
python test_client.py example_jobs/fibonacci.py

# Long running (30s)
python test_client.py example_jobs/long_running.py

# Test timeout (submit with 10s timeout)
curl -X POST "http://localhost:8000/jobs/submit?user_id=test&timeout=10" \
  -F "script=@example_jobs/timeout_job.py"

# Test error handling
python test_client.py example_jobs/error_job.py
```

## 📈 Monitor Activity

```bash
# View all logs
docker-compose logs -f

# View API logs
docker-compose logs -f api

# View worker logs
docker-compose logs -f worker-1 worker-2 worker-3

# Get statistics
curl http://localhost:8000/stats
```

## 🛑 Stop the Platform

```bash
docker-compose down

# Or to remove all data
docker-compose down -v
```

## 💡 Common Tasks

### List All Jobs for a User

```bash
curl http://localhost:8000/users/myuser/jobs
```

### Cancel a Job

```bash
curl -X DELETE http://localhost:8000/jobs/JOB_ID
```

### Scale Workers

```bash
# Add more workers for parallel processing
docker-compose up -d --scale worker=5
```

### Test Rate Limiting

Submit 11 jobs quickly (limit is 10 per hour):
```bash
for i in {1..11}; do
  curl -X POST "http://localhost:8000/jobs/submit?user_id=ratelimit_test&timeout=60" \
    -F "script=@example_jobs/hello_world.py"
done
```

## 🔧 Troubleshooting

### Services Won't Start
```bash
docker-compose down
docker-compose up -d --build
```

### Check Service Health
```bash
docker-compose ps
docker-compose logs
```

### Jobs Not Processing
```bash
# Check workers are running
docker-compose logs worker-1

# Check queue
curl http://localhost:8000/stats
```

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the API at http://localhost:8000/docs
- Create your own Python scripts and submit them
- Customize configuration in `.env` file

---

**Need Help?** Check logs with `docker-compose logs` or visit the API docs at http://localhost:8000/docs


