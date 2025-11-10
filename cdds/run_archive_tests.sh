#!/bin/bash
cd /home/ubuntu/projects/CDDS/cdds
python -m pytest cdds/tests/archive/ -v --tb=short
