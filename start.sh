#!/bin/bash
# Start Latitude — run both backend and frontend

echo "Starting Latitude..."
echo ""

# Start backend
cd "$(dirname "$0")/backend"
source venv/bin/activate
echo "Starting backend on port 8001..."
python3 main.py &
BACKEND_PID=$!

# Start frontend
cd "$(dirname "$0")/frontend"
echo "Starting frontend on port 5173..."
npm run dev -- --port 5173 &
FRONTEND_PID=$!

echo ""
echo "==========================================="
echo "  Latitude is running:"
echo "  Frontend: http://localhost:5173"
echo "  Backend:  http://localhost:8001"
echo "  API docs: http://localhost:8001/docs"
echo "==========================================="
echo ""
echo "Press Ctrl+C to stop all services."

# Wait for both
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait $BACKEND_PID $FRONTEND_PID
