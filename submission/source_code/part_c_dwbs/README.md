# Part C: Distributed Web-based System (DWBS) — FastAPI REST

## Overview
A stateless RESTful Campus Resource Information Service built with **Python FastAPI** and **JSON**, returning standard HTTP status codes (`200 OK`, `201 Created`, `400 Bad Request`, `404 Not Found`, `409 Conflict`, `422 Unprocessable Entity`).

## Endpoints
- `GET /health` — Service health status
- `GET /resources` — List campus resources (supports `?category=...&available=true`)
- `GET /resources/{id}` — Retrieve single resource details
- `POST /reservations` — Create a reservation request (stateless JSON body)
- `GET /reservations` — List reservations (supports `?requester_id=...`)
- `DELETE /reservations/{id}` — Cancel a reservation

## Run Instructions

```powershell
# Install dependencies (if needed)
pip install -r requirements.txt

# Terminal 1: Start REST Service
python server.py --host 127.0.0.1 --port 8000

# Terminal 2: Run API Consumer Demo
python client.py --base-url http://127.0.0.1:8000 --demo

# Or run individual commands:
python client.py --base-url http://127.0.0.1:8000 resources
python client.py --base-url http://127.0.0.1:8000 resource LAB-101
```
