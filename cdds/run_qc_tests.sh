#!/bin/bash
# Run QC tests

echo "Running QC tests..."
python -m pytest cdds/tests/qc/ -v --tb=short
