#!/bin/bash
cd /home/chubert/myProjects/CDDS/cdds
python -m coverage erase
python -m coverage run --source=cdds/archive -m pytest tests/test_archive/ -q
python -m coverage report -m
