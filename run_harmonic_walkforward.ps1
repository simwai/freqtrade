# Walk-Forward Pipeline for HarmonicDivergence - Full 2024
# Run in external window to monitor progress

param(
    [string]$Timerange = "20240101-20241231",
    [string]$Timeframe = "15m",
    [int]$Epochs = 100,
    [int]$Jobs = 2,
    [string]$Loss = "SortinoCalmarHyperOptLoss",
    [int]$MinTrades = 10,
    [int]$TrainDays = 90,
    [int]$TestDays = 14,
    [int]$StepDays = 7,
    [string]$Reference = "BTC/USDC",
    [int]$CorrTrainDays = 90,
    [string]$CorrTimeframe = "1h",
    [float]$CorrThreshold = 0.80,
    [int]$CorrTop = 15
)

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "HarmonicDivergence Walk-Forward Pipeline" -ForegroundColor Cyan
Write-Host "Full 2024: $Timerange" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

$ErrorActionPreference = "Stop"
$repoRoot = "M:\Documents\Programming\Python\freqtrade"
Set-Location $repoRoot

function Write-Status($msg) {
    $ts = Get-Date -Format "HH:mm:ss"
    Write-Host "[$ts] $msg" -ForegroundColor Green
}

function Write-ErrorMsg($msg) {
    $ts = Get-Date -Format "HH:mm:ss"
    Write-Host "[$ts] ERROR: $msg" -ForegroundColor Red
}

# Step 1: Compute correlated pairs
Write-Status "Step 1/5: Computing BTC-correlated pairs..."
try {
    pdm run python user_data/scripts/compute_correlated_pairs.py `
        --reference $Reference `
        --test-start "20240101-" `
        --train-days $CorrTrainDays `
        --timeframe $CorrTimeframe `
        --threshold $CorrThreshold `
        --top $CorrTop `
        --write-config user_data/config_harmonic_walkforward.json
    Write-Status "Correlated pairs computed and config written"
} catch {
    Write-ErrorMsg "Failed to compute correlated pairs: $_"
    exit 1
}

# Verify config exists
$configPath = "user_data/config_harmonic_walkforward.json"
if (-not (Test-Path $configPath)) {
    Write-ErrorMsg "Config not generated: $configPath"
    exit 1
}

# Step 2: Add walk-forward section to config
Write-Status "Step 2/5: Adding walk-forward section to config..."
$json = Get-Content $configPath -Raw | ConvertFrom-Json
$json.walk_forward = @{
    train_days = $TrainDays
    test_days  = $TestDays
    step_days  = $StepDays
}
$json.spaces = @("buy", "roi", "stoploss", "trailing")
$json.hyperopt_loss = $Loss
$json.epochs = $Epochs
$json.job_workers = $Jobs
$json.min_trades = $MinTrades
$json | ConvertTo-Json -Depth 10 | Set-Content $configPath
Write-Status "Walk-forward config updated"

# Step 3: Run walk-forward
Write-Status "Step 3/5: Starting walk-forward optimization..."
Write-Status "Timerange: $Timerange | Train: ${TrainDays}d Test: ${TestDays}d Step: ${StepDays}d"
Write-Status "Epochs: $Epochs | Jobs: $Jobs | Loss: $Loss | MinTrades: $MinTrades"
Write-Status "This will run ~40 windows. Check progress below..."

try {
    pdm run python user_data/scripts/run_walkforward_batch.py `
        --config $configPath `
        --strategies HarmonicDivergence `
        --timerange $Timerange `
        --timeframe $Timeframe `
        --epochs $Epochs `
        --jobs $Jobs `
        --loss $Loss `
        --min-trades $MinTrades
    Write-Status "Walk-forward completed successfully"
} catch {
    Write-ErrorMsg "Walk-forward failed: $_"
    exit 1
}

# Step 4: Ingest results
Write-Status "Step 4/5: Ingesting walk-forward results..."
try {
    pdm run python user_data/scripts/ingest_results.py
    Write-Status "Results ingested"
} catch {
    Write-ErrorMsg "Ingest failed: $_"
}

# Step 5: Build report
Write-Status "Step 5/5: Building dashboard report..."
try {
    pdm run python user_data/scripts/build_report.py
    Write-Status "Report built - check dashboard at http://localhost:8080 (if server running)"
} catch {
    Write-ErrorMsg "Report build failed: $_"
}

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "PIPELINE COMPLETE" -ForegroundColor Cyan
Write-Host "Check walk-forward results in:" -ForegroundColor Cyan
Write-Host "  user_data/walk_forward/HarmonicDivergence/*/walk_forward.json" -ForegroundColor Gray
Write-Host "============================================" -ForegroundColor Cyan