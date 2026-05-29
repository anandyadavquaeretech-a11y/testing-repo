#!/bin/bash

# Navigate to the script's directory
cd "$(dirname "$0")"

echo "Stopping Docker containers..."
docker compose down

echo "Stopping ngrok tunnel..."
pkill -f "ngrok http" || true

echo ""
echo "✅ Everything has been shut down successfully!"
