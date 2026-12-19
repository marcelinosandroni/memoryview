#!/bin/bash
cd "$(dirname "$0")"
python3 scan.py && python3 insights.py; python3 build.py
