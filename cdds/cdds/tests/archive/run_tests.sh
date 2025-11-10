#!/bin/bash
# Script to run archive module tests

echo "=========================================="
echo "Running CDDS Archive Module Tests"
echo "=========================================="
echo ""

cd /home/ubuntu/projects/CDDS/cdds

echo "Test files found:"
ls -lh cdds/tests/archive/test_*.py
echo ""

echo "Running tests..."
python -m pytest cdds/tests/archive/ -v --tb=short

echo ""
echo "=========================================="
echo "To run with coverage:"
echo "python -m pytest cdds/tests/archive/ -v --cov=cdds.archive --cov-report=term-missing"
echo "=========================================="
