# PowerShell startup script for Distributed Job Execution Platform

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Distributed Job Execution Platform" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
try {
    docker info | Out-Null
    Write-Host "✓ Docker is running" -ForegroundColor Green
    Write-Host ""
} catch {
    Write-Host "❌ Error: Docker is not running" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again" -ForegroundColor Yellow
    exit 1
}

# Build and start services
Write-Host "🚀 Building and starting services..." -ForegroundColor Yellow
Write-Host ""

docker-compose up -d --build

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host "  ✅ Platform started successfully!" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Services:" -ForegroundColor Cyan
    Write-Host "  - API:              http://localhost:8000" -ForegroundColor White
    Write-Host "  - API Docs:         http://localhost:8000/docs" -ForegroundColor White
    Write-Host "  - Health Check:     http://localhost:8000/health" -ForegroundColor White
    Write-Host "  - PgAdmin:          http://localhost:5050" -ForegroundColor White
    Write-Host "  - Redis Commander:  http://localhost:8081" -ForegroundColor White
    Write-Host ""
    Write-Host "To view logs:" -ForegroundColor Cyan
    Write-Host "  docker-compose logs -f" -ForegroundColor White
    Write-Host ""
    Write-Host "To stop:" -ForegroundColor Cyan
    Write-Host "  docker-compose down" -ForegroundColor White
    Write-Host ""
    Write-Host "To test:" -ForegroundColor Cyan
    Write-Host "  python test_client.py example_jobs\hello_world.py" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "❌ Error starting services" -ForegroundColor Red
    Write-Host "Check logs with: docker-compose logs" -ForegroundColor Yellow
    exit 1
}

