#!/bin/bash

# Function to handle shutdown
cleanup() {
    echo "Stopping services..."
    kill $(jobs -p)
    exit
}

trap cleanup SIGINT SIGTERM

# Start Backend in background
echo "Starting Backend on port 8000..."
uvicorn backend.main:app --host 0.0.0.0 --port 8000 &

# Wait for backend to be ready
echo "Waiting for backend..."
sleep 5

# Start Frontend
echo "Starting Frontend..."
# Streamlit listens on $PORT (from Render) or defaults to 8501
PORT="${PORT:-8501}"
echo "Streamlit using port $PORT"

streamlit run frontend/dashboard.py --server.port=$PORT --server.address=0.0.0.0 &

# Wait for any process to exit
wait -n

# Exit with status of process that exited first
exit $?
