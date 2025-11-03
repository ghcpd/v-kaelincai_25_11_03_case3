#!/bin/bash
# Run tests for Project B (Post-Optimization)

echo "Running Tests for Project B - Post-Optimization"
echo "==============================================="
echo ""

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Set Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Create logs directory
mkdir -p logs
mkdir -p performance

# Run tests and capture output
LOG_FILE="logs/log_optimized.txt"
echo "Test execution started at $(date)" > "$LOG_FILE"
echo "=======================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

python -m pytest tests/test_optimized.py -v --tb=short 2>&1 | tee -a "$LOG_FILE"

# Check if tests passed
if [ ${PIPESTATUS[0]} -eq 0 ]; then
    echo "" | tee -a "$LOG_FILE"
    echo "✓ All tests completed" | tee -a "$LOG_FILE"
else
    echo "" | tee -a "$LOG_FILE"
    echo "✗ Some tests failed" | tee -a "$LOG_FILE"
fi

echo "" | tee -a "$LOG_FILE"
echo "Test execution completed at $(date)" >> "$LOG_FILE"
echo "" 
echo "Results saved to: $LOG_FILE"
echo "Performance metrics saved to: performance/time_optimized.txt"
