# Quick Start Guide for Windows

## Running the Performance Optimization Evaluation on Windows

### Prerequisites
- Python 3.8 or higher installed
- PowerShell (comes with Windows)

### Option 1: Run Everything (Recommended)

Open PowerShell in the project root directory and run:

```powershell
# If execution policy prevents scripts, run this first (as Administrator):
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run all tests
.\run_all.ps1
```

This will:
1. Set up both Project A and Project B
2. Run all tests
3. Generate performance comparison report

### Option 2: Run Projects Manually

#### Project A (Pre-Optimization)

```powershell
cd project_a

# Setup
.\setup.ps1

# Run tests
.\run_tests.ps1

cd ..
```

#### Project B (Post-Optimization)

```powershell
cd project_b

# Setup
.\setup_optimized.ps1

# Run tests
.\run_tests.ps1

cd ..
```

### Option 3: Manual Python Commands

If you prefer not to use PowerShell scripts:

```powershell
# Project A
cd project_a
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest tests\test_original.py -v
cd ..

# Project B
cd project_b
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements_optimized.txt
python -m pytest tests\test_optimized.py -v
cd ..
```

### Viewing Results

After running the tests, you'll find:

- **Comparison Report**: `reports\compare_report.md`
- **Project A Logs**: `project_a\logs\log_original.txt`
- **Project B Logs**: `project_b\logs\log_optimized.txt`
- **Performance Metrics**: 
  - `project_a\performance\time_original.txt`
  - `project_b\performance\time_optimized.txt`

### Common Issues

#### "Execution Policy" Error

If you get an error about execution policy, run PowerShell as Administrator and execute:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### "pytest not found" Error

Install pytest manually:

```powershell
pip install pytest
```

Or use the Python module syntax:

```powershell
python -m pytest tests\test_original.py -v
```

#### Virtual Environment Not Activating

Make sure you're using the correct activation command:

```powershell
# PowerShell
.\venv\Scripts\Activate.ps1

# NOT: source venv/Scripts/activate (that's for bash)
```

### Next Steps

After running the tests, read:
1. `reports\compare_report.md` - Detailed performance comparison
2. `README.md` - Complete documentation

### Expected Output

You should see:
- ✅ All tests passing for both projects
- Performance metrics showing 3-10x speedup in Project B
- Detailed comparison report generated

### Support

For detailed documentation, see `README.md` in the project root.
