# AI SDLC Automator - Stop All Services
# PowerShell script to stop all services and Docker containers

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 59) -ForegroundColor Cyan
Write-Host "🛑 AI SDLC Automator - Stopping Services" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""

# Function to stop processes on specific ports
function Stop-ProcessOnPort {
    param([int]$Port)
    
    $connections = netstat -ano | Select-String ":$Port\s" | Select-String "LISTENING"
    
    foreach ($conn in $connections) {
        $parts = $conn -split '\s+' | Where-Object { $_ -ne '' }
        $pid = $parts[-1]
        
        if ($pid -match '^\d+$') {
            try {
                Write-Host "   Stopping process on port $Port (PID: $pid)..." -ForegroundColor Gray
                Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                Write-Host "   ✅ Stopped" -ForegroundColor Green
            } catch {
                Write-Host "   ⚠️  Could not stop PID $pid" -ForegroundColor Yellow
            }
        }
    }
}

# Stop services on ports 8000 and 8001
Write-Host "🔌 Stopping microservices..." -ForegroundColor Yellow
Stop-ProcessOnPort -Port 8000
Stop-ProcessOnPort -Port 8001
Write-Host ""

# Stop PostgreSQL container
Write-Host "🐘 Stopping PostgreSQL..." -ForegroundColor Yellow
$postgresRunning = docker ps --filter "name=postgres-incident" --format "{{.Names}}" 2>$null
if ($postgresRunning -eq "postgres-incident") {
    docker stop postgres-incident 2>$null | Out-Null
    Write-Host "   ✅ PostgreSQL stopped" -ForegroundColor Green
} else {
    Write-Host "   ℹ️  PostgreSQL not running" -ForegroundColor Gray
}
Write-Host ""

# Optional: Stop Docker Desktop
Write-Host "🐳 Docker Desktop Control" -ForegroundColor Yellow
$response = Read-Host "   Stop Docker Desktop too? (y/N)"
if ($response -eq 'y' -or $response -eq 'Y') {
    Write-Host "   Stopping Docker Desktop..." -ForegroundColor Gray
    Stop-Process -Name "Docker Desktop" -Force -ErrorAction SilentlyContinue
    Write-Host "   ✅ Docker Desktop stop requested" -ForegroundColor Green
} else {
    Write-Host "   ℹ️  Docker Desktop left running" -ForegroundColor Gray
}
Write-Host ""

Write-Host "✅ All services stopped!" -ForegroundColor Green
Write-Host ""
