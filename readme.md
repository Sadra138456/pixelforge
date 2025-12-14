# PixelForge API

PixelForge is an image processing API that converts uploaded images to grayscale using a scalable microservice architecture with Redis queue for job management.

## Architecture

The project consists of three main components:

- **API Service** (Sanic): Handles image uploads and status checking
- **Worker Service**: Processes images in background using PIL
- **Redis Broker**: Manages the job queue and status storage

## Features

- Upload images via REST API
- Automatic grayscale conversion
- Real-time status tracking
- Scalable architecture with Docker Compose
- Persistent job queue using Redis

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.12+ (for local development)

### Running with Docker Compose

```bash
# Start all services
docker-compose up --build

# Run in detached mode
docker-compose up -d --build
```

The services will be available at:
- **API**: http://localhost:8000
- **Redis**: localhost:6379

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Start Redis locally (or use Docker)
docker run -d -p 6379:6379 redis:alpine

# Start the API
python api.py

# Start the worker (in another terminal)
python worker.py
```

## API Endpoints

### Upload Image
```http
POST /uploads
Content-Type: multipart/form-data

# Form field: image (image file)
```

**Response:**
```json
{
  "status": "Job received and queued immediately",
  "job_id": "uuid-here",
  "check_url": "/status/uuid-here"
}
```

### Check Status
```http
GET /status/{job_id}
```

**Response (Processing):**
```json
{
  "job_id": "uuid-here",
  "status": "processing"
}
```

**Response (Completed):**
```json
{
  "job_id": "uuid-here",
  "status": "completed",
  "result_path": "uuid-here_bw.jpg"
}
```

## Environment Variables

- `REDIS_HOST`: Redis server hostname (default: `localhost`)

## Project Structure

```
.
├── api.py                 # Sanic API server
├── worker.py              # Background image processor
├── docker-compose.yml     # Service orchestration
├── Dockerfile             # Container configuration
├── requirements.txt       # Python dependencies
└── .github/workflows/ci.yml # CI/CD pipeline
```

## Development

### Code Quality

The project uses:
- **Flake8** for linting
- **GitHub Actions** for CI/CD
- **Docker** for containerization

### Running Tests

```bash
# Run linting
flake8 api.py worker.py --count --max-complexity=10 --max-line-length=100 --statistics
```

### CI/CD

The project includes GitHub Actions that:
- Run on push to main branch
- Execute linting checks
- Validate Docker configuration
- Test with Python 3.12

## Troubleshooting

### Common Issues

1. **Redis Connection Error**
   - Ensure Redis is running: `docker ps | grep redis`
   - Check REDIS_HOST environment variable

2. **Worker Not Processing**
   - Verify worker service is running
   - Check Redis queue: `docker-compose exec redis redis-cli LLEN image_queue`

3. **File Permission Issues**
   - Ensure uploads directory exists and is writable
   - Check Docker volume mappings

### Logs

```bash
# View API logs
docker-compose logs api

# View Worker logs
docker-compose logs worker

# View Redis logs
docker-compose logs redis_broker
```

## Scaling

To scale the worker service:

```bash
# Scale to 3 workers
docker-compose up -d --scale worker=3
```

## License

This project is open source and available under the MIT License.