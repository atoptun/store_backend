# Store Backend

Store Backend is a small order-processing demo built with FastAPI, Celery, Redis, and MongoDB. It exposes two purchase flows: one that enqueues a Celery task and one that writes directly to MongoDB. The project also includes Flower for Celery monitoring and Locust scripts for load testing.
The project's goal is 1000 RPS.

## Features

- FastAPI HTTP API for purchase operations
- Celery background processing with Redis as broker and result backend
- MongoDB persistence
- Flower monitoring for task visibility
- Locust load-testing scenarios for `/purchase` and `/purchase_direct`
- Docker-based development and production environments

## Architecture

The application is split into a few simple services:

- `web` runs the FastAPI application
- `celery_worker` consumes purchase tasks from Redis
- `redis` stores Celery broker messages and task metadata
- `mongo` stores product inventory data
- `flower` provides a task monitoring UI
- `locust` runs load tests against the API

Request flow:

1. `/purchase` accepts an HTTP request and enqueues a Celery task.
2. The Celery worker consumes the task and updates product stock in MongoDB.
3. `/purchase_direct` updates MongoDB immediately without Celery.

## Requirements

- Docker and Docker Compose
- Python 3.14 if you want to run locally without containers
- Redis and MongoDB available for non-container setups

## Installation

### Using Docker

Before starting the stack, create your local environment file from the example template:

```bash
cp .env.example .env
```

Build and start the production stack:

```bash
./start.sh
```

Stop the stack:

```bash
./stop.sh
```

### Local Python setup

If you want to run the app directly on the host, install dependencies with `uv`:

```bash
uv sync
```

Then start the API with the configured FastAPI entry point:

```bash
uv run fastapi run --host 0.0.0.0 --port 8000 app/main.py
```

### Development quick start

If you want live reload with Docker Compose watch, use the helper script:

```bash
./start_watch.sh
```

This starts the development stack from [compose.yml](compose.yml) with watch mode enabled and scales the Celery worker to 4 processes.

## Running the Application

### Production stack

The production configuration is defined in [compose.prod.yml](compose.prod.yml). It runs:

- FastAPI behind Gunicorn with Uvicorn workers
- Celery workers
- Redis
- MongoDB
- Flower
- Locust

To start it manually:

```bash
docker compose -f compose.prod.yml up -d --build --scale celery_worker=4
```

To stop it:

```bash
docker compose -f compose.prod.yml down
```

### Development stack

The development configuration is defined in [compose.yml](compose.yml). It uses Docker Compose watch settings, debugpy, and live reload for the web service.

```bash
docker compose -f compose.yml up --build
```

## API

### `GET /`

Returns basic application and MongoDB information.

### `POST /purchase`

Queues a Celery task that purchases a product asynchronously.

Example request:

```json
{
  "user_id": 1,
  "product_id": 42,
  "purchased_count": 1
}
```

Example response:

```json
{
  "task_id": "<celery-task-id>",
  "status": "PENDING"
}
```

### `POST /purchase_direct`

Updates inventory directly in MongoDB without Celery.

Example request:

```json
{
  "user_id": 1,
  "product_id": 42,
  "purchased_count": 1
}
```

Example response:

```json
{
  "status": "success"
}
```

## Load Testing

The Locust scenarios are located in [locust/locust_script.py](locust/locust_script.py).

The default Compose service exposes Locust at:

- `http://localhost:8089`

It contains two user classes:

- one that hits `/purchase`
- one that hits `/purchase_direct`

## Testing

Load testing was performed with Locust at 500 concurrent users.

Observed results:

- `/purchase_direct` reached up to 2000 RPS
  ![Direct options](/docs/direct_options.png)
  ![Direct result](/docs/direct.png)
- `/purchase` reached up to 1100 RPS
  ![Celery options](/docs/celery_redis_options.png)
  ![Celery result](/docs/celery_redis.png)

These numbers reflect the current Docker-based setup and the difference between direct MongoDB writes and Celery-based task enqueueing.

## Monitoring

Flower is available at:

- `http://localhost:5555`

Flower should be used as a monitoring tool for observing tasks, queues, and workers. It should not be treated as the system health signal.

## Troubleshooting

- If `/purchase` slows down under load, check Redis backlog, Celery worker logs, and MongoDB latency.
- If Flower does not refresh, verify that Celery task events are enabled and that the Flower log file path is writable.
- If the API is not reachable, confirm that the Compose services are up and that port `8000` is not already in use.
