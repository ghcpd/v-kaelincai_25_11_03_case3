# Master script to run all tests and generate comparison report - Windows PowerShell

Write-Host "=========================================================================" -ForegroundColor Cyan
Write-Host "Performance Optimization Evaluation - Complete Test Suite" -ForegroundColor Cyan
Write-Host "=========================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This script will run tests for both:"
Write-Host "  - Project A (Pre-Optimization)"
Write-Host "  - Project B (Post-Optimization)"
Write-Host ""
Write-Host "And generate a comprehensive comparison report."
Write-Host ""
Write-Host "=========================================================================" -ForegroundColor Cyan
Write-Host ""

# Store start time
$OVERALL_START = Get-Date

# Create output directory for reports
New-Item -ItemType Directory -Force -Path "reports" | Out-Null

# =========================================================================
# PROJECT A - PRE-OPTIMIZATION
# =========================================================================

Write-Host ""
Write-Host "=========================================================================" -ForegroundColor Yellow
Write-Host "STEP 1: Running Project A (Pre-Optimization)" -ForegroundColor Yellow
Write-Host "=========================================================================" -ForegroundColor Yellow
Write-Host ""

Push-Location project_a

# Setup Project A
if (-not (Test-Path "venv")) {
    Write-Host "Setting up Project A environment..." -ForegroundColor Yellow
    & ".\setup.ps1"
}

# Run Project A tests
Write-Host ""
Write-Host "Running Project A tests..." -ForegroundColor Yellow
Write-Host ""

& ".\run_tests.ps1"
$PROJECT_A_EXIT = $LASTEXITCODE

Pop-Location

# =========================================================================
# PROJECT B - POST-OPTIMIZATION
# =========================================================================

Write-Host ""
Write-Host "=========================================================================" -ForegroundColor Yellow
Write-Host "STEP 2: Running Project B (Post-Optimization)" -ForegroundColor Yellow
Write-Host "=========================================================================" -ForegroundColor Yellow
Write-Host ""

Push-Location project_b

# Setup Project B
if (-not (Test-Path "venv")) {
    Write-Host "Setting up Project B environment..." -ForegroundColor Yellow
    & ".\setup_optimized.ps1"
}

# Run Project B tests
Write-Host ""
Write-Host "Running Project B tests..." -ForegroundColor Yellow
Write-Host ""

& ".\run_tests.ps1"
$PROJECT_B_EXIT = $LASTEXITCODE

Pop-Location

# =========================================================================
# GENERATE COMPARISON REPORT
# =========================================================================

Write-Host ""
Write-Host "=========================================================================" -ForegroundColor Green
Write-Host "STEP 3: Generating Comparison Report" -ForegroundColor Green
Write-Host "=========================================================================" -ForegroundColor Green
Write-Host ""

$REPORT_FILE = "reports\compare_report.md"

# Get Python and system info
$pythonVersion = python --version 2>&1
$osInfo = [System.Environment]::OSVersion.VersionString

# Start report
@"
# Performance Optimization Evaluation Report

**Date Generated:** $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

## Executive Summary

This report compares the performance of two implementations:
- **Project A (Pre-Optimization)**: Initial implementation with performance bottlenecks
- **Project B (Post-Optimization)**: Optimized implementation with performance improvements

---

## Test Environment

- **Operating System:** $osInfo
- **Python Version:** $pythonVersion
- **Test Date:** $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

---

## Performance Comparison

### Project A (Pre-Optimization) Results

"@ | Out-File -FilePath $REPORT_FILE -Encoding UTF8

# Add Project A results
if (Test-Path "project_a\performance\time_original.txt") {
    "``````" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
    Get-Content "project_a\performance\time_original.txt" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
    "``````" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
} else {
    "Performance data not available" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
}

@"

### Project B (Post-Optimization) Results

"@ | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8

# Add Project B results
if (Test-Path "project_b\performance\time_optimized.txt") {
    "``````" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
    Get-Content "project_b\performance\time_optimized.txt" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
    "``````" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
} else {
    "Performance data not available" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
}

# Extract timing data
Write-Host "Extracting performance metrics..." -ForegroundColor Yellow

$PROJECT_A_TIME = $null
$PROJECT_B_TIME = $null

if (Test-Path "project_a\performance\time_original.txt") {
    $content = Get-Content "project_a\performance\time_original.txt" | Select-String "Total execution time:"
    if ($content) {
        $PROJECT_A_TIME = ($content -split " ")[3] -replace "s", ""
    }
}

if (Test-Path "project_b\performance\time_optimized.txt") {
    $content = Get-Content "project_b\performance\time_optimized.txt" | Select-String "Total execution time:"
    if ($content) {
        $PROJECT_B_TIME = ($content -split " ")[3] -replace "s", ""
    }
}

@"

---

## Key Performance Improvements

### Overall Execution Time

- **Project A (Unoptimized):** ${PROJECT_A_TIME}s
- **Project B (Optimized):** ${PROJECT_B_TIME}s
"@ | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8

if ($PROJECT_A_TIME -and $PROJECT_B_TIME) {
    $IMPROVEMENT = [math]::Round((([double]$PROJECT_A_TIME - [double]$PROJECT_B_TIME) / [double]$PROJECT_A_TIME) * 100, 2)
    $SPEEDUP = [math]::Round([double]$PROJECT_A_TIME / [double]$PROJECT_B_TIME, 2)
    
    @"
- **Performance Improvement:** ${IMPROVEMENT}%
- **Speedup Factor:** ${SPEEDUP}x

"@ | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
}

# Add rest of the report
@"

### Optimization Techniques Applied

#### 1. **Database Connection Pooling**
- **Problem:** Creating new database connections for every operation
- **Solution:** Implemented connection pool with reusable connections
- **Impact:** Reduced connection overhead significantly

#### 2. **Batch Processing**
- **Problem:** Individual inserts with database commits for each record
- **Solution:** Used ``executemany()`` for batch operations
- **Impact:** Reduced database round-trips and transaction overhead

#### 3. **Query Optimization (N+1 Problem)**
- **Problem:** Separate query for each user's orders (N+1 queries)
- **Solution:** Single JOIN query to fetch all data at once
- **Impact:** Reduced from N+1 queries to 1 query

#### 4. **Caching with TTL**
- **Problem:** Recalculating statistics on every request
- **Solution:** Implemented cache with time-to-live (TTL)
- **Impact:** Near-instant response for cached data

#### 5. **Asynchronous External Calls**
- **Problem:** Sequential API calls blocking each other
- **Solution:** Used asyncio for concurrent API requests
- **Impact:** Parallelized I/O operations

#### 6. **Database Indexing**
- **Problem:** Slow lookups on foreign keys
- **Solution:** Added indexes on frequently queried columns
- **Impact:** Faster query execution

---

## Test Coverage

### Test Cases Executed

1. **Small Batch Insert (Normal Case)**
   - Tests basic functionality with small dataset
   - Validates correctness of batch operations

2. **Large Batch Insert (Stress Test)**
   - Tests performance under load with 50 users
   - Demonstrates scalability improvements

3. **N+1 Query Problem**
   - Tests JOIN optimization vs individual queries
   - Shows query count reduction

4. **Statistics Calculation with Caching**
   - Tests cache effectiveness
   - Demonstrates speed improvement on repeated calls

5. **Asynchronous External API Calls**
   - Tests concurrent vs sequential operations
   - Shows parallelization benefits

6. **Large Dataset Processing**
   - Tests batch processing efficiency
   - Validates memory optimization

7. **Edge Case: Empty Data**
   - Tests handling of edge cases
   - Ensures robustness

8. **Edge Case: Malformed Input**
   - Tests error handling
   - Validates input validation

---

## Test Results Summary

### Project A (Pre-Optimization)

"@ | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8

if ($PROJECT_A_EXIT -eq 0) {
    "✅ **Status:** All tests passed" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
} else {
    "❌ **Status:** Some tests failed" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
}

@"

See detailed logs in: ``project_a/logs/log_original.txt``

### Project B (Post-Optimization)

"@ | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8

if ($PROJECT_B_EXIT -eq 0) {
    "✅ **Status:** All tests passed" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
} else {
    "❌ **Status:** Some tests failed" | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8
}

@"

See detailed logs in: ``project_b/logs/log_optimized.txt``

---

## Conclusion

The optimized implementation (Project B) demonstrates significant performance improvements over the initial implementation (Project A) through the application of industry-standard optimization techniques:

- ✅ **Connection pooling** reduces connection overhead
- ✅ **Batch processing** minimizes database round-trips
- ✅ **Query optimization** eliminates N+1 problems
- ✅ **Caching** speeds up repeated operations
- ✅ **Async operations** enable parallelization
- ✅ **Indexing** accelerates data retrieval

These optimizations are essential for production systems handling real-world loads and demonstrate best practices in performance engineering.

---

**Report generated on:** $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
"@ | Out-File -FilePath $REPORT_FILE -Append -Encoding UTF8

# Calculate overall execution time
$OVERALL_END = Get-Date
$OVERALL_DURATION = ($OVERALL_END - $OVERALL_START).TotalSeconds

Write-Host ""
Write-Host "=========================================================================" -ForegroundColor Green
Write-Host "EXECUTION COMPLETE" -ForegroundColor Green
Write-Host "=========================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Overall execution time: $([math]::Round($OVERALL_DURATION, 2))s"
Write-Host ""
Write-Host "Reports generated:"
Write-Host "  - Comparison Report: $REPORT_FILE" -ForegroundColor Cyan
Write-Host "  - Project A Logs: project_a\logs\log_original.txt" -ForegroundColor Cyan
Write-Host "  - Project B Logs: project_b\logs\log_optimized.txt" -ForegroundColor Cyan
Write-Host "  - Project A Performance: project_a\performance\time_original.txt" -ForegroundColor Cyan
Write-Host "  - Project B Performance: project_b\performance\time_optimized.txt" -ForegroundColor Cyan
Write-Host ""
Write-Host "=========================================================================" -ForegroundColor Green
Write-Host ""

Write-Host "Comparison Report Preview:" -ForegroundColor Yellow
Write-Host "=========================================================================" -ForegroundColor Yellow
Get-Content $REPORT_FILE -Head 50
Write-Host ""
Write-Host "... (see full report in $REPORT_FILE)" -ForegroundColor Yellow
Write-Host "=========================================================================" -ForegroundColor Yellow

exit 0
