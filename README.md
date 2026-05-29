# Rabbit Webhook Ingestion Service

A production-ready GitHub Webhook Ingestion Pipeline built with FastAPI, PostgreSQL, and RabbitMQ.

## Architecture

1. **FastAPI**: Serves the `/webhook/github` endpoint to receive webhooks from GitHub.
2. **PostgreSQL**: Used for persistent storage, keeping track of repositories and the raw webhook events using `JSONB`.
3. **RabbitMQ**: Message broker used for asynchronous task queueing.

## Features

- **Security**: Verifies the `X-Hub-Signature-256` HMAC signature.
- **Idempotency**: Prevents duplicate processing using `X-GitHub-Delivery` headers.
- **Event Filtering**: Only processes `pull_request`, `issues`, and `release` events.
- **Reliability**: If RabbitMQ is unavailable, events remain safely stored in the PostgreSQL database as `PENDING` and can be retried.

## Getting Started

Refer to `ingestion/commands.txt` for detailed instructions on running the infrastructure via Docker Compose and setting up a local ngrok tunnel.
