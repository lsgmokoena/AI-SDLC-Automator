# AI SDLC Automator - Startup Script
# PowerShell script to start Docker, Database, and all Services

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 59) -ForegroundColor Cyan
Write-Host "AI SDLC Automator - Starting Services" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""

# Function to check if Docker is running
function Test-DockerRunning {
    try {
        $null = docker ps 2>&1
        return $LASTEXITCODE -eq 0
    } catch {
        return $false
    }
}

# Function to start Docker Desktop
function Start-DockerDesktop {
    Write-Host "Starting Docker Desktop..." -ForegroundColor Yellow
    
    # Common Docker Desktop paths
    $dockerPaths = @(
        "$env:ProgramFiles\Docker\Docker\Docker Desktop.exe",
        "${env:ProgramFiles(x86)}\Docker\Docker\Docker Desktop.exe",
        "$env:LOCALAPPDATA\Docker\Docker Desktop.exe"
    )
    
    $dockerExe = $dockerPaths | Where-Object { Test-Path $_ } | Select-Object -First 1
    
    if (-not $dockerExe) {
        Write-Host "Docker Desktop not found. Please install Docker Desktop from https://www.docker.com/products/docker-desktop" -ForegroundColor Red
        exit 1
    }
    
    # Start Docker Desktop
    Start-Process -FilePath $dockerExe
    
    # Wait for Docker to be ready (max 60 seconds)
    Write-Host "   Waiting for Docker to be ready..." -ForegroundColor Gray
    $timeout = 60
    $elapsed = 0
    while (-not (Test-DockerRunning) -and $elapsed -lt $timeout) {
        Start-Sleep -Seconds 2
        $elapsed += 2
        Write-Host "   ." -NoNewline -ForegroundColor Gray
    }
    Write-Host ""
    
    if (-not (Test-DockerRunning)) {
        Write-Host "Docker Desktop failed to start within $timeout seconds. Please start it manually." -ForegroundColor Red
        exit 1
    }
    
    Write-Host "Docker Desktop is running" -ForegroundColor Green
}

# Check if Docker is running, start it if not
Write-Host "Checking Docker Desktop..." -ForegroundColor Yellow
if (-not (Test-DockerRunning)) {
    Start-DockerDesktop
} else {
    Write-Host "Docker Desktop is already running" -ForegroundColor Green
}
Write-Host ""

# Start PostgreSQL if not running
Write-Host "Checking PostgreSQL..." -ForegroundColor Yellow
$postgresRunning = docker ps --filter "name=postgres-incident" --format "{{.Names}}"
if ($postgresRunning -ne "postgres-incident") {
    Write-Host "   Starting PostgreSQL container..." -ForegroundColor Gray
    docker start postgres-incident 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "   Creating new PostgreSQL container..." -ForegroundColor Gray
        docker run --name postgres-incident `
          -e POSTGRES_USER=postgres `
          -e POSTGRES_PASSWORD=postgres `
          -e POSTGRES_DB=incident_db `
          -p 5432:5432 `
          -d postgres:17
    }
    Write-Host "   Waiting for PostgreSQL to be ready..." -ForegroundColor Gray
    Start-Sleep -Seconds 5
}
Write-Host "PostgreSQL running" -ForegroundColor Green
Write-Host ""

# Initialize database if needed
Write-Host "Setting up database..." -ForegroundColor Yellow
$incidentDir = Join-Path (Get-Location) "ai-incident-assistant"
if (Test-Path "$incidentDir\rebuild_db.py") {
    Push-Location $incidentDir
    if (Test-Path ".\venv\Scripts\Activate.ps1") {
        & .\venv\Scripts\python.exe rebuild_db.py 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Database initialized" -ForegroundColor Green
        } else {
            Write-Host "Database may need manual setup" -ForegroundColor Yellow
        }
    }
    Pop-Location
} else {
    Write-Host "Database check skipped" -ForegroundColor Gray
}
Write-Host ""

# Function to start a service in a new window
function Start-Service {
    param(
        [string]$ServiceName,
        [string]$Directory,
        [int]$Port,
        [string]$Color
    )
    
    Write-Host "Starting $ServiceName (Port $Port)..." -ForegroundColor $Color
    
    $scriptBlock = @"
Set-Location '$Directory'
if (Test-Path '.\venv\Scripts\Activate.ps1') {
    .\venv\Scripts\Activate.ps1
} else {
    Write-Host 'Creating virtual environment...' -ForegroundColor Yellow
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    Write-Host 'Installing dependencies...' -ForegroundColor Yellow
    pip install -r requirements.txt -q
}
Write-Host ''
Write-Host '=' -NoNewline -ForegroundColor Cyan
Write-Host ('=' * 59) -ForegroundColor Cyan
Write-Host '$ServiceName Running' -ForegroundColor Cyan
Write-Host 'Port: $Port' -ForegroundColor Cyan
Write-Host 'Press Ctrl+C to stop' -ForegroundColor Gray
Write-Host ('=' * 60) -ForegroundColor Cyan
Write-Host ''
uvicorn main:app --reload --port $Port
"@
    
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $scriptBlock
}

# Get current directory
$rootDir = Get-Location

# Start AI Incident Assistant (Port 8000)
$incidentDir = Join-Path $rootDir "ai-incident-assistant"
Start-Service -ServiceName "AI Incident Assistant" -Directory $incidentDir -Port 8000 -Color "Magenta"

# Wait a bit before starting second service
Start-Sleep -Seconds 2

# Start AI Analysis Service (Port 8001)
$analysisDir = Join-Path $rootDir "ai-analysis-service"
Start-Service -ServiceName "AI Analysis Service" -Directory $analysisDir -Port 8001 -Color "Yellow"

Write-Host ""
Write-Host "Both services starting..." -ForegroundColor Green
Write-Host ""
Write-Host "Access points:" -ForegroundColor Cyan
Write-Host "   Incident Assistant: http://127.0.0.1:8000/docs" -ForegroundColor Gray
Write-Host "   AI Analysis:        http://127.0.0.1:8001/docs" -ForegroundColor Gray
Write-Host ""
Write-Host "To test:" -ForegroundColor Cyan
Write-Host "   cd ai-incident-assistant" -ForegroundColor Gray
Write-Host "   python test_detection.py" -ForegroundColor Gray
Write-Host ""
Write-Host "Services are running in separate windows. Close this window." -ForegroundColor Yellow
