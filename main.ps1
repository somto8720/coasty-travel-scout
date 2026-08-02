$ErrorActionPreference = "Stop"
$apiKey = $env:COASTY_API_KEY # Set this environment variable before running!
$headers = @{
    "X-API-Key" = $apiKey
    "Content-Type" = "application/json"
}

Write-Host "1. Provisioning a new Coasty machine..." -ForegroundColor Cyan
$machineBody = @{ display_name = "trader-machine" } | ConvertTo-Json
$machineRes = Invoke-RestMethod -Uri "https://coasty.ai/v1/machines" -Headers $headers -Method Post -Body $machineBody
$machineId = $machineRes.id
Write-Host "   Machine provisioned: $machineId" -ForegroundColor Green

Write-Host "`n2. Defining and creating the Stock Trader workflow..." -ForegroundColor Cyan
$definition = @{
    steps = @(
        @{
            id = "trade"
            type = "task"
            task = "Navigate to tradingview.com. Look up the chart for TSLA. Analyze the candlestick chart. If the stock looks like it's breaking out or trending upwards, click the Paper Trading Buy button to purchase shares. If not, do nothing. Wait for the order to confirm."
            save_as = "trade_result"
        }
    )
}

$workflowBody = @{
    name = "Autonomous TSLA Trader"
    slug = "autonomous-tsla-trader"
    definition = $definition
} | ConvertTo-Json -Depth 10

$workflowRes = Invoke-RestMethod -Uri "https://coasty.ai/v1/workflows" -Headers $headers -Method Post -Body $workflowBody
$wfId = $workflowRes.id
Write-Host "   Workflow Created: $wfId (version $($workflowRes.version))" -ForegroundColor Green

Write-Host "`n3. Starting workflow run on machine $machineId..." -ForegroundColor Cyan
$runBody = @{
    machine_id = $machineId
    budget_cents = 200
} | ConvertTo-Json -Depth 5

$runRes = Invoke-RestMethod -Uri "https://coasty.ai/v1/workflows/$wfId/runs" -Headers $headers -Method Post -Body $runBody
$runId = $runRes.id
Write-Host "   Run Started! Run ID: $runId" -ForegroundColor Green

Write-Host "`n4. Polling for completion..." -ForegroundColor Cyan
$terminalStates = @("succeeded", "failed", "cancelled", "timed_out")
$status = $runRes.status

while ($status -notin $terminalStates) {
    Start-Sleep -Seconds 5
    $pollRes = Invoke-RestMethod -Uri "https://coasty.ai/v1/runs/$runId" -Headers $headers -Method Get
    $status = $pollRes.status
    $steps = if ($pollRes.steps_completed) { $pollRes.steps_completed } else { 0 }
    Write-Host "   Status: $status | Steps Completed: $steps"
}

Write-Host "`nWorkflow Execution Finished!" -ForegroundColor Cyan
Write-Host "Final Status: $($pollRes.status)" -ForegroundColor Yellow
if ($pollRes.result) {
    Write-Host "Result: $($pollRes.result | ConvertTo-Json -Depth 10)" -ForegroundColor Yellow
}
