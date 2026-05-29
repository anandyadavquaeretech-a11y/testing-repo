#!/bin/bash

# Navigate to the script's directory
cd "$(dirname "$0")"

echo "Starting Docker containers..."
docker compose up -d

echo "Starting ngrok tunnel in the background..."
# Kill any existing ngrok process first to avoid conflicts
pkill -f "ngrok http" || true

# Run ngrok in the background and pipe output to a log file
nohup ngrok http --domain=outrank-corset-pushchair.ngrok-free.dev 8000 > ngrok.log 2>&1 &

echo ""
echo "✅ Everything is running!"
echo "✅ Webhook URL: https://outrank-corset-pushchair.ngrok-free.dev/webhook/github"
echo "✅ You can view ngrok output in: ngrok.log"
echo "✅ You can view app logs with: docker compose logs -f app"
