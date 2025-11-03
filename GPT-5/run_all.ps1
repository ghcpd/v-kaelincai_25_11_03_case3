$ErrorActionPreference = 'Stop'
Push-Location project_a
powershell -ExecutionPolicy Bypass -File .\setup.ps1
powershell -ExecutionPolicy Bypass -File .\run_tests.ps1
Pop-Location

Push-Location project_b
powershell -ExecutionPolicy Bypass -File .\setup_optimized.ps1
powershell -ExecutionPolicy Bypass -File .\run_tests.ps1
Pop-Location

python .\generate_report.py
Write-Host 'All tests executed. See compare_report.md for summary.'