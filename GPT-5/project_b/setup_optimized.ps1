$ErrorActionPreference = 'Stop'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements_optimized.txt
Write-Host 'Project B environment ready.'