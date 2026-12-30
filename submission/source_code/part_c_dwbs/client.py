"""
DCRMS Part C: RESTful API Consumer Client.

Demonstrates stateless HTTP/JSON communication with the FastAPI web service,
handling success (200, 201) and error (400, 404, 409, 422, connection refused) responses.
"""

import argparse
import json
import sys
from typing import Any, Dict

import requests


def print_http_exchange(label: str, resp: requests.Response) -> None:
    print(f"\n[{label}] {resp.request.method} {resp.url}")
    print(
        f"  HTTP {resp.status_code} {resp.reason} | "
        f"X-Stateless-Mode={resp.headers.get('X-Stateless-Mode')} | "
        f"X-Request-ID={resp.headers.get('X-Request-ID')}"
    )
    try:
        body = resp.json()
        print("  JSON Body:", json.dumps(body, indent=2))
    except ValueError:
        print("  Raw Body:", resp.text)


def run_demo(base_url: str) -> None:
    print("\n=== PART C (DWBS / RESTFUL HTTP+JSON) AUTOMATED DEMONSTRATION ===")

    try:
        # 1. GET /resources
        r1 = requests.get(f"{base_url}/resources", timeout=5)
        print_http_exchange("1. GET /resources", r1)

        # 2. GET /resources/{id}
        r2 = requests.get(f"{base_url}/resources/LAB-101", timeout=5)
        print_http_exchange("2. GET /resources/LAB-101", r2)

        # 3. POST /reservations (201 Created)
        payload: Dict[str, Any] = {
            "resource_id": "LAB-101",
            "requester_id": "STU-2024-003",
            "requester_name": "Daniel Tan",
            "date": "2026-12-31",
            "time_slot": "16:00-18:00",
            "purpose": "REST API Integration Testing",
        }
        r3 = requests.post(f"{base_url}/reservations", json=payload, timeout=5)
        print_http_exchange("3. POST /reservations (Valid)", r3)
        created_id = r3.json().get("reservation_id") if r3.status_code == 201 else None

        # 4. Stateless duplicate conflict -> 409 Conflict
        r4 = requests.post(f"{base_url}/reservations", json=payload, timeout=5)
        print_http_exchange("4. POST /reservations (Duplicate Conflict -> 409)", r4)

        # 5. Unknown resource -> 404 Not Found
        r5 = requests.get(f"{base_url}/resources/UNKNOWN-999", timeout=5)
        print_http_exchange("5. GET /resources/UNKNOWN-999 (404 Not Found)", r5)

        # 6. Malformed JSON payload -> 422 Unprocessable Entity
        r6 = requests.post(
            f"{base_url}/reservations",
            json={"resource_id": "LAB-101", "date": "bad-date"},
            timeout=5,
        )
        print_http_exchange("6. POST /reservations (Invalid Schema -> 422)", r6)

        # 7. Cleanup demo reservation
        if created_id:
            r7 = requests.delete(f"{base_url}/reservations/{created_id}", timeout=5)
            print_http_exchange("7. DELETE /reservations/{id} (Cleanup)", r7)

    except requests.ConnectionError as exc:
        print(
            f"\n[DWBS-Client][ERROR:SERVER_UNAVAILABLE] Could not reach {base_url}: {exc}",
            file=sys.stderr,
        )
        sys.exit(2)

    print("\n=== PART C AUTOMATED DEMO COMPLETE ===")


def main() -> None:
    parser = argparse.ArgumentParser(description="DCRMS Part C REST API Consumer")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="Service base URL")
    parser.add_argument("--demo", action="store_true", help="Run full REST demo suite")

    sub = parser.add_subparsers(dest="command")
    sub.add_parser("resources", help="GET /resources")

    get_res = sub.add_parser("resource", help="GET /resources/{id}")
    get_res.add_argument("resource_id")

    book = sub.add_parser("reserve", help="POST /reservations")
    book.add_argument("--resource", required=True)
    book.add_argument("--requester-id", required=True)
    book.add_argument("--requester-name", required=True)
    book.add_argument("--date", required=True)
    book.add_argument("--slot", required=True)
    book.add_argument("--purpose", required=True)

    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    if args.demo or not args.command:
        run_demo(base)
        return

    try:
        if args.command == "resources":
            resp = requests.get(f"{base}/resources", timeout=5)
            print_http_exchange("GET /resources", resp)
        elif args.command == "resource":
            resp = requests.get(f"{base}/resources/{args.resource_id}", timeout=5)
            print_http_exchange(f"GET /resources/{args.resource_id}", resp)
        elif args.command == "reserve":
            resp = requests.post(
                f"{base}/reservations",
                json={
                    "resource_id": args.resource,
                    "requester_id": args.requester_id,
                    "requester_name": args.requester_name,
                    "date": args.date,
                    "time_slot": args.slot,
                    "purpose": args.purpose,
                },
                timeout=5,
            )
            print_http_exchange("POST /reservations", resp)
    except requests.ConnectionError as exc:
        print(f"[DWBS-Client][ERROR:SERVER_UNAVAILABLE] {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
