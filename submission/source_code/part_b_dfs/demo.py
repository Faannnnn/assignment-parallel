"""
Automated multi-client and error-handling demonstration for DCRMS Part B (DFS).

Shows:
  1. Client A (bound on 127.0.0.1) uploads campus resource documents.
  2. Client B (bound on distinct local endpoint 127.0.0.2 if supported, or separate socket)
     lists available files and retrieves Client A's uploaded file with SHA-256 verification.
  3. Clean handling of FILE_NOT_FOUND, INVALID_REQUEST (bad action + path traversal),
     and SERVER_UNAVAILABLE errors.
"""

import argparse
import os
import shutil

from client import DFSClient, DFSClientError
from protocol import compute_sha256


def main() -> None:
    parser = argparse.ArgumentParser(description="DCRMS Part B Automated Demo")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9100)
    args = parser.parse_args()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    sample_file = os.path.join(base_dir, "sample_docs", "lab_safety_guidelines.txt")
    sample_file_2 = os.path.join(base_dir, "sample_docs", "gpu_cluster_SOP.txt")
    download_dir = os.path.join(base_dir, "demo_client_b_downloads")
    if os.path.exists(download_dir):
        shutil.rmtree(download_dir)
    os.makedirs(download_dir, exist_ok=True)

    print("\n=== PART B (DFS / TCP SOCKETS) AUTOMATED DEMONSTRATION ===")

    client_a = DFSClient(host=args.host, port=args.port, bind_host="127.0.0.1")
    # Distinct local loopback endpoint 127.0.0.2 demonstrates separate network endpoints on Windows/Linux
    client_b = DFSClient(host=args.host, port=args.port, bind_host="127.0.0.2")

    print("\n1) Client A (endpoint 127.0.0.1) uploading campus documents...")
    up1 = client_a.upload_file(sample_file, resource_id="LAB-101", uploader="STU-A-001")
    print(f"   -> Uploaded: {up1['filename']} ({up1['size']} bytes, from {up1['uploaded_from']})")
    up2 = client_a.upload_file(sample_file_2, resource_id="EQP-401", uploader="STAFF-A-002")
    print(f"   -> Uploaded: {up2['filename']} ({up2['size']} bytes, from {up2['uploaded_from']})")

    print("\n2) Client B (separate endpoint 127.0.0.2) listing repository files...")
    try:
        files = client_b.list_files()
    except DFSClientError:
        # Fallback if OS disables 127.0.0.2 loopback binding
        client_b = DFSClient(host=args.host, port=args.port)
        files = client_b.list_files()
    for f in files:
        print(f"   - {f['filename']} | {f['size']}B | Resource={f['resource_id']} | Uploader={f['uploader']}")

    print("\n3) Client B downloading file uploaded by Client A & verifying SHA-256...")
    dest_path = os.path.join(download_dir, "lab_safety_guidelines.txt")
    dl = client_b.download_file("lab_safety_guidelines.txt", dest_path)
    orig_sha = compute_sha256(sample_file)
    print(f"   -> Saved to: {dl['saved_to']}")
    print(f"   -> Original SHA-256  : {orig_sha}")
    print(f"   -> Downloaded SHA-256: {dl['sha256']}")
    print(f"   -> Integrity Match   : {orig_sha == dl['sha256']}")

    print("\n4) Error Test A: FILE_NOT_FOUND (requesting 'missing_manual.pdf')...")
    try:
        client_b.download_file("missing_manual.pdf", os.path.join(download_dir, "missing.pdf"))
    except DFSClientError as err:
        print(f"   -> Caught [{err.error_code}]: {err.message}")

    print("\n5) Error Test B: INVALID_REQUEST (unknown action & path traversal attempt)...")
    bad_action_resp = client_b.send_raw_request({"action": "DROP_ALL"})
    print(f"   -> Unknown action response: {bad_action_resp}")
    traversal_resp = client_b.send_raw_request({"action": "DOWNLOAD", "filename": "../../secret.txt"})
    print(f"   -> Path traversal response: {traversal_resp}")

    print("\n6) Error Test C: SERVER_UNAVAILABLE (connecting to stopped port 9199)...")
    offline_client = DFSClient(host=args.host, port=args.port + 99, timeout=1.5)
    try:
        offline_client.list_files()
    except DFSClientError as err:
        print(f"   -> Caught [{err.error_code}]: {err.message}")

    print("\n=== PART B AUTOMATED DEMO COMPLETE ===")


if __name__ == "__main__":
    main()
