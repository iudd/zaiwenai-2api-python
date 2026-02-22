#!/bin/bash

# Zaiwen 2API - VPS Direct Python Deployment Script (Low Memory Optimized)
# Environment: Linux (Ubuntu/Debian recommended)

echo "🚀 Starting Zaiwen 2API Pure Python Deployment..."

# 1. Update & Install Python dependencies
echo "[1/4] Checking Python environment..."
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-venv sqlite3

# 2. Setup Virtual Environment
echo "[2/4] Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# 3. Install Server Optimized Requirements
echo "[3/4] Installing dependencies (Server Mode)..."
pip install --upgrade pip
pip install -r requirements-server.txt

# 4. Starting Service in Background
echo "[4/4] Starting service on port 8345..."
# Kill existing process if running on same port
fuser -k 8345/tcp > /dev/null 2>&1

# Run in background using nohup
# Using --no-access-log to save more memory/IO
nohup venv/bin/python3 -m uvicorn app.entry:app --host 0.0.0.0 --port 8345 --no-access-log > server.log 2>&1 &

echo "✅ Deployment Successful!"
echo "------------------------------------------------"
echo "🌐 Dashboard: http://YOUR_VPS_IP:8345/dashboard"
echo "🤖 API Base: http://YOUR_VPS_IP:8345/v1"
echo "📄 Logs: tail -f server.log"
echo "------------------------------------------------"
