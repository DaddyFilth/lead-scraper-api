# Lead Scraper API

Production-ready FastAPI + Celery lead scraping engine.

## Quick Start
```bash
pip install -r requirements/dev.txt
uvicorn main:app --reload
```

## Docker
```bash
cd docker && docker compose up --build
```

## API Usage
```bash
# Create a job
curl -X POST http://localhost:8000/api/v1/jobs \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key" \
  -d '{"name":"OKC roofers","source":"google_maps","config":{"query":"roofing contractors","location":"Oklahoma City, OK","max_results":10}}'

# Start the job
curl -X POST http://localhost:8000/api/v1/jobs/{job_id}/start \
  -H "X-API-Key: dev-key"

# Get leads
curl http://localhost:8000/api/v1/leads/job/{job_id} \
  -H "X-API-Key: dev-key"
```
# lead-scraper-api
