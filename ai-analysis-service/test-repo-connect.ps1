# Quick Test - Repository Connection
# Super simple test for the /repositories/connect endpoint

$body = @{
    "repo" = "facebook/react"
    "token" = $null  # No token needed for public repos
    "branch" = "main"  # Specify branch (optional, defaults to "main")
} | ConvertTo-Json

Write-Host "Testing repository connection..." -ForegroundColor Cyan
Write-Host "Repo: facebook/react" -ForegroundColor Yellow
Write-Host "Branch: main" -ForegroundColor Yellow
Write-Host ""

try {
    $response = Invoke-RestMethod -Uri "http://127.0.0.1:8001/repositories/connect" -Method POST -Body $body -ContentType "application/json" -TimeoutSec 60
    
    Write-Host "SUCCESS!" -ForegroundColor Green
    Write-Host "Repository: $($response.repo_name)" -ForegroundColor White
    Write-Host "Files Processed: $($response.files_processed)" -ForegroundColor White
    Write-Host "Status: $($response.status)" -ForegroundColor White
    Write-Host "Message: $($response.message)" -ForegroundColor White
} catch {
    Write-Host "FAILED!" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
}
