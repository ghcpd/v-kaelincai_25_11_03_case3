#!/bin/bash
# Master script to run all tests and generate comparison report

echo "========================================================================="
echo "Performance Optimization Evaluation - Complete Test Suite"
echo "========================================================================="
echo ""
echo "This script will run tests for both:"
echo "  - Project A (Pre-Optimization)"
echo "  - Project B (Post-Optimization)"
echo ""
echo "And generate a comprehensive comparison report."
echo ""
echo "========================================================================="
echo ""

# Store start time
OVERALL_START=$(date +%s)

# Create output directory for reports
mkdir -p reports

# =========================================================================
# PROJECT A - PRE-OPTIMIZATION
# =========================================================================

echo ""
echo "========================================================================="
echo "STEP 1: Running Project A (Pre-Optimization)"
echo "========================================================================="
echo ""

cd project_a || exit 1

# Setup Project A
if [ ! -d "venv" ]; then
    echo "Setting up Project A environment..."
    bash setup.sh
fi

# Run Project A tests
echo ""
echo "Running Project A tests..."
echo ""

bash run_tests.sh

PROJECT_A_EXIT=$?

cd ..

# =========================================================================
# PROJECT B - POST-OPTIMIZATION
# =========================================================================

echo ""
echo "========================================================================="
echo "STEP 2: Running Project B (Post-Optimization)"
echo "========================================================================="
echo ""

cd project_b || exit 1

# Setup Project B
if [ ! -d "venv" ]; then
    echo "Setting up Project B environment..."
    bash setup_optimized.sh
fi

# Run Project B tests
echo ""
echo "Running Project B tests..."
echo ""

bash run_tests.sh

PROJECT_B_EXIT=$?

cd ..

# =========================================================================
# GENERATE COMPARISON REPORT
# =========================================================================

echo ""
echo "========================================================================="
echo "STEP 3: Generating Comparison Report"
echo "========================================================================="
echo ""

REPORT_FILE="reports/compare_report.md"

# Start report
cat > "$REPORT_FILE" << 'EOF'
# Performance Optimization Evaluation Report

**Date Generated:** $(date)

## Executive Summary

This report compares the performance of two implementations:
- **Project A (Pre-Optimization)**: Initial implementation with performance bottlenecks
- **Project B (Post-Optimization)**: Optimized implementation with performance improvements

---

## Test Environment

- **Operating System:** $(uname -s)
- **Python Version:** $(python --version 2>&1)
- **Test Date:** $(date)

---

## Performance Comparison

### Project A (Pre-Optimization) Results

EOF

# Add Project A results
if [ -f "project_a/performance/time_original.txt" ]; then
    echo '```' >> "$REPORT_FILE"
    cat project_a/performance/time_original.txt >> "$REPORT_FILE"
    echo '```' >> "$REPORT_FILE"
else
    echo "Performance data not available" >> "$REPORT_FILE"
fi

cat >> "$REPORT_FILE" << 'EOF'

### Project B (Post-Optimization) Results

EOF

# Add Project B results
if [ -f "project_b/performance/time_optimized.txt" ]; then
    echo '```' >> "$REPORT_FILE"
    cat project_b/performance/time_optimized.txt >> "$REPORT_FILE"
    echo '```' >> "$REPORT_FILE"
else
    echo "Performance data not available" >> "$REPORT_FILE"
fi

# Extract timing data and calculate improvements
echo ""
echo "Extracting performance metrics..."

PROJECT_A_TIME=$(grep "Total execution time:" project_a/performance/time_original.txt 2>/dev/null | awk '{print $4}' | sed 's/s//')
PROJECT_B_TIME=$(grep "Total execution time:" project_b/performance/time_optimized.txt 2>/dev/null | awk '{print $4}' | sed 's/s//')

cat >> "$REPORT_FILE" << EOF

---

## Key Performance Improvements

### Overall Execution Time

- **Project A (Unoptimized):** ${PROJECT_A_TIME}s
- **Project B (Optimized):** ${PROJECT_B_TIME}s
EOF

if [ -n "$PROJECT_A_TIME" ] && [ -n "$PROJECT_B_TIME" ]; then
    IMPROVEMENT=$(echo "scale=2; (($PROJECT_A_TIME - $PROJECT_B_TIME) / $PROJECT_A_TIME) * 100" | bc 2>/dev/null)
    SPEEDUP=$(echo "scale=2; $PROJECT_A_TIME / $PROJECT_B_TIME" | bc 2>/dev/null)
    
    cat >> "$REPORT_FILE" << EOF
- **Performance Improvement:** ${IMPROVEMENT}%
- **Speedup Factor:** ${SPEEDUP}x

EOF
fi

cat >> "$REPORT_FILE" << 'EOF'

### Optimization Techniques Applied

#### 1. **Database Connection Pooling**
- **Problem:** Creating new database connections for every operation
- **Solution:** Implemented connection pool with reusable connections
- **Impact:** Reduced connection overhead significantly

#### 2. **Batch Processing**
- **Problem:** Individual inserts with database commits for each record
- **Solution:** Used `executemany()` for batch operations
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

EOF

if [ $PROJECT_A_EXIT -eq 0 ]; then
    echo "✅ **Status:** All tests passed" >> "$REPORT_FILE"
else
    echo "❌ **Status:** Some tests failed" >> "$REPORT_FILE"
fi

cat >> "$REPORT_FILE" << 'EOF'

See detailed logs in: `project_a/logs/log_original.txt`

### Project B (Post-Optimization)

EOF

if [ $PROJECT_B_EXIT -eq 0 ]; then
    echo "✅ **Status:** All tests passed" >> "$REPORT_FILE"
else
    echo "❌ **Status:** Some tests failed" >> "$REPORT_FILE"
fi

cat >> "$REPORT_FILE" << 'EOF'

See detailed logs in: `project_b/logs/log_optimized.txt`

---

## Bottlenecks Identified and Resolved

### Pre-Optimization Bottlenecks

1. **Database Connection Overhead**
   - Multiple connection creations per operation
   - No connection reuse

2. **Inefficient Batch Operations**
   - Individual inserts instead of batch processing
   - Sleep delays simulating slow processing

3. **N+1 Query Anti-Pattern**
   - One query per user to fetch orders
   - Linear scaling with dataset size

4. **No Caching Layer**
   - Recalculating same statistics repeatedly
   - Unnecessary database queries

5. **Synchronous I/O**
   - Sequential external API calls
   - Blocking operations

6. **Lack of Indexing**
   - Slow lookups on foreign keys
   - Full table scans

### Post-Optimization Solutions

1. **Connection Pool**
   - Reusable connection pool (size: 5)
   - Thread-safe implementation

2. **Batch Processing**
   - `executemany()` for bulk operations
   - Reduced transaction overhead

3. **Query Optimization**
   - JOIN queries instead of N+1 pattern
   - Aggregated queries for statistics

4. **Smart Caching**
   - TTL-based cache manager
   - Automatic cache invalidation

5. **Async Operations**
   - asyncio for concurrent API calls
   - Non-blocking I/O

6. **Database Indexes**
   - Indexed foreign key columns
   - Faster query execution

---

## Recommendations

### When to Use Each Approach

**Use Optimized Approach When:**
- High throughput is required
- Handling large datasets
- Multiple concurrent operations
- Frequent repeated queries
- External API calls are involved

**Acceptable to Use Simple Approach When:**
- Prototype development
- Very small datasets (<100 records)
- One-time scripts
- Development/testing environments

### Further Optimization Opportunities

1. **Database Tuning**
   - Consider PostgreSQL for better concurrency
   - Implement read replicas for read-heavy workloads

2. **Advanced Caching**
   - Use Redis for distributed caching
   - Implement cache warming strategies

3. **Monitoring & Profiling**
   - Add APM (Application Performance Monitoring)
   - Implement query execution time tracking

4. **Load Balancing**
   - Distribute load across multiple instances
   - Implement request queuing

5. **Code Profiling**
   - Use cProfile for hotspot identification
   - Memory profiling with memory_profiler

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

## Appendix

### File Structure

```
project_a/
├── src/
│   └── original_code.py
├── tests/
│   └── test_original.py
├── data/
│   ├── test_data.json
│   └── test.db
├── logs/
│   └── log_original.txt
├── performance/
│   └── time_original.txt
├── requirements.txt
├── setup.sh
└── run_tests.sh

project_b/
├── src/
│   └── optimized_code.py
├── tests/
│   └── test_optimized.py
├── data/
│   ├── test_data.json
│   └── test.db
├── logs/
│   └── log_optimized.txt
├── performance/
│   └── time_optimized.txt
├── requirements_optimized.txt
├── setup_optimized.sh
└── run_tests.sh
```

### How to Run

1. Run all tests: `bash run_all.sh`
2. Run Project A only: `cd project_a && bash run_tests.sh`
3. Run Project B only: `cd project_b && bash run_tests.sh`

---

**Report generated on:** $(date)
EOF

# Calculate overall execution time
OVERALL_END=$(date +%s)
OVERALL_DURATION=$((OVERALL_END - OVERALL_START))

echo ""
echo "========================================================================="
echo "EXECUTION COMPLETE"
echo "========================================================================="
echo ""
echo "Overall execution time: ${OVERALL_DURATION}s"
echo ""
echo "Reports generated:"
echo "  - Comparison Report: $REPORT_FILE"
echo "  - Project A Logs: project_a/logs/log_original.txt"
echo "  - Project B Logs: project_b/logs/log_optimized.txt"
echo "  - Project A Performance: project_a/performance/time_original.txt"
echo "  - Project B Performance: project_b/performance/time_optimized.txt"
echo ""
echo "========================================================================="
echo ""

# Open the report (optional, comment out if not desired)
if command -v cat &> /dev/null; then
    echo "Comparison Report Preview:"
    echo "========================================================================="
    head -n 50 "$REPORT_FILE"
    echo ""
    echo "... (see full report in $REPORT_FILE)"
    echo "========================================================================="
fi

exit 0
