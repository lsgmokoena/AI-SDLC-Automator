# Trigger Real Incidents - UPP Service Errors
# Sends actual error logs from /productorder/call-back endpoint

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Triggering Real Incidents from UPP Service" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://127.0.0.1:8000"
$endpoint = "/productorder/call-back"

# Error 1: Order not found
Write-Host "Sending Error 1: Order not found (25 times)..." -ForegroundColor Yellow
for ($i = 1; $i -le 25; $i++) {
    $body = @{
        "message" = "Error: no order found for order 2880556 with reference to 224fccc9-c403-48df-b6b2-faabecaf97a0#2880556 at OrderService.processOrderCallback (/home/app/dist/services/order.service.js:1746:19)"
        "log_level" = "ERROR"
        "endpoint" = $endpoint
    } | ConvertTo-Json

    try {
        Invoke-RestMethod -Uri "$baseUrl/logs/" -Method POST -Body $body -ContentType "application/json" | Out-Null
        Write-Host "  [$i/25] Sent" -ForegroundColor Gray
    } catch {
        Write-Host "  [$i/25] Failed: $($_.Exception.Message)" -ForegroundColor Red
    }
    Start-Sleep -Milliseconds 100
}

Write-Host ""
Write-Host "Waiting 35 seconds for incident detection..." -ForegroundColor Cyan
Start-Sleep -Seconds 35

# Error 2: Cannot read properties of undefined
Write-Host ""
Write-Host "Sending Error 2: Cannot read properties of undefined (25 times)..." -ForegroundColor Yellow
for ($i = 1; $i -le 25; $i++) {
    $body = @{
        "message" = "TypeError: Cannot read properties of undefined (reading 'order') at OrderService.processOrderCallback (/home/app/dist/services/order.service.js:1846:75)"
        "log_level" = "ERROR"
        "endpoint" = $endpoint
    } | ConvertTo-Json

    try {
        Invoke-RestMethod -Uri "$baseUrl/logs/" -Method POST -Body $body -ContentType "application/json" | Out-Null
        Write-Host "  [$i/25] Sent" -ForegroundColor Gray
    } catch {
        Write-Host "  [$i/25] Failed: $($_.Exception.Message)" -ForegroundColor Red
    }
    Start-Sleep -Milliseconds 100
}

Write-Host ""
Write-Host "Waiting 35 seconds for incident detection..." -ForegroundColor Cyan
Start-Sleep -Seconds 35

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Done! Checking incidents..." -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""

# Get incidents
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/incidents/" -Method GET
    
    Write-Host "Total Incidents Created: $($response.total)" -ForegroundColor Green
    Write-Host ""
    
    foreach ($incident in $response.incidents) {
        Write-Host "Incident #$($incident.id): $($incident.title)" -ForegroundColor Cyan
        Write-Host "  Status: $($incident.status)" -ForegroundColor White
        Write-Host "  Severity: $($incident.severity)" -ForegroundColor Yellow
        Write-Host "  AI Summary: $($incident.ai_summary)" -ForegroundColor White
        Write-Host "  AI Root Cause: $($incident.ai_root_cause)" -ForegroundColor Magenta
        Write-Host "  AI Suggested Fix:" -ForegroundColor Green
        Write-Host "    $($incident.ai_suggested_fix)" -ForegroundColor White
        Write-Host "  Confidence: $($incident.ai_confidence)" -ForegroundColor Gray
        Write-Host ""
    }
    
    Write-Host "View details at: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
    
} catch {
    Write-Host "Error fetching incidents: $($_.Exception.Message)" -ForegroundColor Red
}
