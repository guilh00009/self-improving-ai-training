#!/bin/bash
cd /app/self_improving_ai_2153
echo "Running validation..."
python validate_environment.py
echo ""
echo "Running initialization tests..."
python init_project.py