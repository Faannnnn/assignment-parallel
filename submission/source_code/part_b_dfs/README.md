# Part B: Distributed File System (DFS) — TCP Sockets

## Overview
A multi-threaded Distributed Document Repository built on **raw TCP sockets** (`socket` + `threading`) with a custom length-prefixed JSON header and 64 KiB chunked binary streaming protocol (`protocol.py`).

## Features
- **Upload, Download, and Listing** with persistent metadata (`_metadata.json`) and SHA-256 integrity verification.
- **Multi-Client & Multi-Endpoint Operation**: Client A (`127.0.0.1`) uploads a document that Client B (`127.0.0.2` or separate machine IP) lists and downloads independently.
- **Error Handling**: `FILE_NOT_FOUND`, `INVALID_REQUEST` (malformed actions, path traversal `..`), `INTEGRITY_ERROR`, and `SERVER_UNAVAILABLE`.

## Run Instructions

```powershell
# Terminal 1: Start TCP File Server
python server.py --host 0.0.0.0 --port 9100

# Terminal 2: Run Automated Multi-Client Demo + Error Tests
python demo.py --host 127.0.0.1 --port 9100

# Or run individual CLI commands:
python client.py --host 127.0.0.1 --port 9100 upload sample_docs\lab_safety_guidelines.txt --resource LAB-101 --uploader STU-001
python client.py --host 127.0.0.1 --port 9100 list
python client.py --host 127.0.0.1 --port 9100 download lab_safety_guidelines.txt --out downloads\lab_safety_guidelines.txt
```
