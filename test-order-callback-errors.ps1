# Test: Trigger Order Callback Incidents
# Simulates real errors from /productorder/call-back endpoint

Write-Host "Testing Order Callback Error Detection..." -ForegroundColor Cyan
Write-Host ""

$endpoint = "/productorder/call-back"
$baseUrl = "http://127.0.0.1:8000"

# Error 1: Order not found
$error1 = @{
    "message" = "Error: no order found for order 2880556 with reference to 224fccc9-c403-48df-b6b2-faabecaf97a0#2880556"
    "log_level" = "ERROR"
    "endpoint" = $endpoint
    "stack_trace" = "at OrderService.processOrderCallback (/home/app/dist/services/order.service.js:1746:19)\n at process.processTicksAndRejections (node:internal/process/task_queues:105:5)\n at async OrderController.processOrderCallBack (/home/app/dist/controllers/order.controller.js:292:28)"
}

# Error 2: Cannot read properties of undefined
$error2 = @{
    "message" = "TypeError: Cannot read properties of undefined (reading 'order')"
    "log_level" = "ERROR"
    "endpoint" = $endpoint
    "stack_trace" = "at OrderService.processOrderCallback (/home/app/dist/services/order.service.js:1846:75)\n at process.processTicksAndRejections (node:internal/process/task_queues:105:5)\n at async OrderController.processOrderCallBack (/home/app/dist/controllers/order.controller.js:292:28)"
}

# Error 3: In Progress Order exists
$error3 = @{
    "message" = "An In Progress Order(s) exists for a different customer on the Service Address Master ID 47443678. Please review order(s): SO2359799"
    "log_level" = "ERROR"
    "endpoint" = $endpoint
    "stack_trace" = "ResultCode: 1, ResultMsgCode: OE-46545"
}

Write-Host "Sending 25 error logs to trigger automatic incident detection..." -ForegroundColor Yellow

# Send errors multiple times to exceed threshold (20 errors)
$count = 0
for ($i = 1; $i -le 10; $i++) {
    try {
        $body1 = $error1 | ConvertTo-Json
        $response1 = Invoke-RestMethod -Uri "$baseUrl/logs/" -Method POST -Body $body1 -ContentType "application/json"
        $count++
        
        $body2 = $error2 | ConvertTo-Json
        $response2 = Invoke-RestMethod -Uri "$baseUrl/logs/" -Method POST -Body $body2 -ContentType "application/json"
        $count++
        
        if ($i -le 5) {
            $body3 = $error3 | ConvertTo-Json
            $response3 = Invoke-RestMethod -Uri "$baseUrl/logs/" -Method POST -Body $body3 -ContentType "application/json"
            $count++
        }
        
        Write-Host "  Sent batch $i ($count logs total)" -ForegroundColor Gray
    } catch {
        Write-Host "  Error sending logs: $_" -ForegroundColor Red
    }
    
    Start-Sleep -Milliseconds 200
}

Write-Host ""
Write-Host "Sent $count error logs" -ForegroundColor Green
Write-Host ""
Write-Host "Waiting 35 seconds for automatic incident detection..." -ForegroundColor Yellow
Start-Sleep -Seconds 35

Write-Host ""
Write-Host "Checking for created incidents..." -ForegroundColor Cyan

try {
    $incidents = Invoke-RestMethod -Uri "$baseUrl/incidents/" -Method GET
    
    if ($incidents.total -gt 0) {
        Write-Host ""
        Write-Host "SUCCESS! Found $($incidents.total) incident(s)" -ForegroundColor Green
        Write-Host ""
        
        foreach ($incident in $incidents.incidents) {
            Write-Host "========================================================" -ForegroundColor Cyan
            Write-Host "Incident ID: $($incident.id)" -ForegroundColor White
            Write-Host "Title: $($incident.title)" -ForegroundColor Yellow
            Write-Host "Status: $($incident.status)" -ForegroundColor White
            Write-Host "Severity: $($incident.severity)" -ForegroundColor White
            Write-Host ""
            
            if ($incident.ai_summary) {
                Write-Host "AI Summary:" -ForegroundColor Cyan
                Write-Host $incident.ai_summary -ForegroundColor White
                Write-Host ""
            }
            
            if ($incident.ai_root_cause) {
                Write-Host "Root Cause:" -ForegroundColor Cyan
                Write-Host $incident.ai_root_cause -ForegroundColor White
                Write-Host ""
            }
            
            if ($incident.ai_suggested_fix) {
                Write-Host "Suggested Fix:" -ForegroundColor Cyan
                Write-Host $incident.ai_suggested_fix -ForegroundColor White
                Write-Host ""
            }
            
            if ($incident.ai_confidence) {
                Write-Host "Confidence: $([math]::Round($incident.ai_confidence * 100, 0))%" -ForegroundColor White
            }
            
            Write-Host "========================================================" -ForegroundColor Cyan
            Write-Host ""
        }
        
        Write-Host ""
        Write-Host "View all incidents: http://127.0.0.1:8000/docs" -ForegroundColor Green
        Write-Host "AI Analysis with Context: http://127.0.0.1:8001/docs" -ForegroundColor Green
        
    } else {
        Write-Host "WARNING: No incidents created yet. Wait a bit longer or check threshold." -ForegroundColor Yellow
    }
    
} catch {
    Write-Host "ERROR checking incidents: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Cyan
