"""
DCRMS Part C: Distributed Web-based System (RESTful Campus Resource Information Service).

Implemented using FastAPI with stateless HTTP/JSON communication, Pydantic request
validation, explicit HTTP status codes (200, 201, 400, 404, 409, 422), and OpenAPI docs.
"""

import argparse
import threading
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Query, Request, Response, status
from pydantic import BaseModel, Field


class ResourceItem(BaseModel):
    resource_id: str
    name: str
    category: str
    location: str
    capacity: int
    available: bool
    amenities: List[str]


class ReservationCreate(BaseModel):
    resource_id: str = Field(..., min_length=2, description="Target campus resource ID")
    requester_id: str = Field(..., min_length=2, description="Student or staff ID")
    requester_name: str = Field(..., min_length=2, description="Full name of requester")
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="Date in YYYY-MM-DD")
    time_slot: str = Field(..., min_length=3, description="Time slot, e.g. 14:00-16:00")
    purpose: str = Field(..., min_length=3, description="Reason for reservation")


class ReservationOut(BaseModel):
    reservation_id: str
    resource_id: str
    resource_name: str
    requester_id: str
    requester_name: str
    date: str
    time_slot: str
    purpose: str
    status: str
    created_at: str


app = FastAPI(
    title="DCRMS RESTful Campus Resource Information Service",
    description="KK34302 Part C (DWBS): Stateless HTTP/JSON Web Service for Campus Resources",
    version="1.0.0",
)

_DATA_LOCK = threading.Lock()
_RESOURCES: Dict[str, ResourceItem] = {
    "LAB-101": ResourceItem(
        resource_id="LAB-101",
        name="Distributed Systems Lab",
        category="Computer Lab",
        location="Block A, Level 1",
        capacity=40,
        available=True,
        amenities=["40 Workstations", "1Gbps LAN", "Smart Projector"],
    ),
    "HALL-201": ResourceItem(
        resource_id="HALL-201",
        name="Main Lecture Hall A",
        category="Lecture Hall",
        location="Block B, Level 2",
        capacity=180,
        available=True,
        amenities=["Dual Screens", "Wireless Mic", "Recording System"],
    ),
    "SEM-302": ResourceItem(
        resource_id="SEM-302",
        name="Collaborative Seminar Room",
        category="Seminar Room",
        location="Block C, Level 3",
        capacity=30,
        available=True,
        amenities=["Interactive Whiteboard", "Video Conferencing"],
    ),
    "EQP-401": ResourceItem(
        resource_id="EQP-401",
        name="Campus GPU Research Cluster",
        category="Computing Equipment",
        location="Data Center, Level 4",
        capacity=8,
        available=True,
        amenities=["8x NVIDIA A100 Nodes", "NVMe Scratch Storage"],
    ),
    "STD-105": ResourceItem(
        resource_id="STD-105",
        name="Digital Media Studio",
        category="Media Facility",
        location="Library Annex, Level 1",
        capacity=12,
        available=False,
        amenities=["Green Screen", "4K Camera Rig", "Acoustic Booth"],
    ),
}

_RESERVATIONS: Dict[str, ReservationOut] = {}
_SEQ = 2000


@app.middleware("http")
async def add_stateless_headers(request: Request, call_next) -> Response:
    """Attach stateless architecture indicators and correlation IDs to every HTTP response."""
    response = await call_next(request)
    response.headers["X-Stateless-Mode"] = "true"
    response.headers["X-Request-ID"] = str(uuid.uuid4())
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/health", tags=["System"])
def health_check() -> Dict[str, str]:
    return {
        "status": "UP",
        "service": "DCRMS-DWBS-REST",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/resources", response_model=Dict[str, object], tags=["Resources"])
def list_resources(
    category: Optional[str] = Query(default=None, description="Filter by category"),
    available: Optional[bool] = Query(default=None, description="Filter by availability"),
) -> Dict[str, object]:
    """Retrieve campus resources with optional stateless query filters."""
    with _DATA_LOCK:
        items = list(_RESOURCES.values())

    if category:
        cat_lower = category.strip().lower()
        items = [r for r in items if r.category.lower() == cat_lower]
    if available is not None:
        items = [r for r in items if r.available == available]

    return {
        "count": len(items),
        "stateless": True,
        "resources": [r.model_dump() for r in items],
    }


@app.get("/resources/{resource_id}", response_model=ResourceItem, tags=["Resources"])
def get_resource(resource_id: str) -> ResourceItem:
    """Retrieve detailed information for a specific campus resource by ID."""
    key = resource_id.strip().upper()
    with _DATA_LOCK:
        resource = _RESOURCES.get(key)
    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campus resource '{key}' was not found.",
        )
    return resource


@app.get("/reservations", response_model=Dict[str, object], tags=["Reservations"])
def list_reservations(
    requester_id: Optional[str] = Query(default=None, description="Filter by requester ID")
) -> Dict[str, object]:
    """List reservations stored in the service."""
    with _DATA_LOCK:
        records = list(_RESERVATIONS.values())
    if requester_id:
        req_norm = requester_id.strip().lower()
        records = [r for r in records if r.requester_id.lower() == req_norm]
    return {"count": len(records), "reservations": [r.model_dump() for r in records]}


@app.post(
    "/reservations",
    response_model=ReservationOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Reservations"],
)
def create_reservation(payload: ReservationCreate) -> ReservationOut:
    """Create a new campus resource reservation via stateless JSON POST."""
    global _SEQ
    key = payload.resource_id.strip().upper()
    slot = payload.time_slot.strip()

    with _DATA_LOCK:
        resource = _RESOURCES.get(key)
        if resource is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cannot reserve unknown resource '{key}'.",
            )
        if not resource.available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Resource '{key}' is currently offline for maintenance.",
            )

        for existing in _RESERVATIONS.values():
            if (
                existing.status == "CONFIRMED"
                and existing.resource_id == key
                and existing.date == payload.date
                and existing.time_slot.lower() == slot.lower()
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Conflict: '{key}' is already reserved on {payload.date} ({slot}).",
                )

        _SEQ += 1
        res_id = f"WEB-RES-{_SEQ}"
        record = ReservationOut(
            reservation_id=res_id,
            resource_id=resource.resource_id,
            resource_name=resource.name,
            requester_id=payload.requester_id.strip(),
            requester_name=payload.requester_name.strip(),
            date=payload.date,
            time_slot=slot,
            purpose=payload.purpose.strip(),
            status="CONFIRMED",
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        _RESERVATIONS[res_id] = record
        return record


@app.delete("/reservations/{reservation_id}", tags=["Reservations"])
def cancel_reservation(reservation_id: str) -> Dict[str, object]:
    """Cancel and remove a reservation by ID."""
    key = reservation_id.strip().upper()
    with _DATA_LOCK:
        record = _RESERVATIONS.get(key)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Reservation '{key}' not found.",
            )
        del _RESERVATIONS[key]
    return {"status": "CANCELLED", "reservation_id": key}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DCRMS Part C: FastAPI RESTful Campus Resource Information Service"
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="HTTP port (default: 8000)")
    args = parser.parse_args()

    print("=" * 60)
    print(" DCRMS Part C: Distributed Web-based System (FastAPI REST)")
    print("=" * 60)
    print(f" Base URL     : http://{args.host}:{args.port}")
    print(f" OpenAPI Docs : http://{args.host}:{args.port}/docs")
    print("=" * 60, flush=True)

    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
