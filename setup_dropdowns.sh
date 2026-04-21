#!/bin/bash
# Setup and Test Guide for Dropdown Lists Feature

echo "=========================================="
echo "Setting Up Dropdown Lists for Image Upload"
echo "========================================="
echo ""

cd "$(dirname "$0")"

# Step 1: Kill any running servers
echo "[1/4] Stopping any running servers..."
pkill -f "python main.py" 2>/dev/null
sleep 2

# Step 2: Clear Python cache
echo "[2/4] Clearing Python cache..."
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null

# Step 3: Initialize hospitals
echo "[3/4] Initializing hospitals..."
python initialize_hospitals.py

# Step 4: Start server
echo "[4/4] Starting server..."
echo ""
echo "Server is starting..."
python main.py

# Note: Keep the server running and test in browser
# Open http://localhost:8000 in your browser
# Go to the Upload Medical Image page 
# You should see dropdown lists for Patients and Hospitals
