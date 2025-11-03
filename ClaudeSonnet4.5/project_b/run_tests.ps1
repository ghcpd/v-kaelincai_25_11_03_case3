# Run tests for Project B (Post-Optimization) - Windows PowerShell

Write-Host "Running Tests for Project B - Post-Optimization" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment if it exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    & ".\venv\Scripts\Activate.ps1"
}

# Set Python path
$env:PYTHONPATH = "$env:PYTHONPATH;$PWD\src"

# Create directories
New-Item -ItemType Directory -Force -Path "logs" | Out-Null
New-Item -ItemType Directory -Force -Path "performance" | Out-Null

# Run tests and capture output
$LOG_FILE = "logs\log_optimized.txt"
"Test execution started at $(Get-Date)" | Out-File -FilePath $LOG_FILE
"=======================================" | Out-File -FilePath $LOG_FILE -Append
"" | Out-File -FilePath $LOG_FILE -Append

# Run pytest
python -m pytest tests\test_optimized.py -v --tb=short 2>&1 | Tee-Object -FilePath $LOG_FILE -Append

# Check if tests passed
if ($LASTEXITCODE -eq 0) {
    "" | Tee-Object -FilePath $LOG_FILE -Append
    "✓ All tests completed" | Tee-Object -FilePath $LOG_FILE -Append
} else {
    "" | Tee-Object -FilePath $LOG_FILE -Append
    "✗ Some tests failed" | Tee-Object -FilePath $LOG_FILE -Append
}

"" | Tee-Object -FilePath $LOG_FILE -Append
"Test execution completed at $(Get-Date)" | Out-File -FilePath $LOG_FILE -Append
Write-Host "" 
Write-Host "Results saved to: $LOG_FILE" -ForegroundColor Green
Write-Host "Performance metrics saved to: performance\time_optimized.txt" -ForegroundColor Green
