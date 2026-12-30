# KK34302 Group Assignment 2 — Distributed Campus Resource Management System (DCRMS)

This submission contains three independently executable and testable distributed applications supporting the **Distributed Campus Resource Management System (DCRMS)** scenario, along with the technical report and presentation slides.

## Folder Structure

```
submission/
├── README.md
├── source_code/
│   ├── part_a_dos/          # Part A: Distributed Object System (Java RMI)
│   ├── part_b_dfs/          # Part B: Distributed File System (Python TCP Sockets)
│   └── part_c_dwbs/         # Part C: Distributed Web-based System (Python FastAPI REST)
├── report/
│   └── KK34302_Assignment2_Technical_Report.pdf
└── slides/
    ├── KK34302_Assignment2_Presentation.pdf
    └── KK34302_Assignment2_Presentation.pptx
```

## Prerequisites

- **Java JDK 17+** (verified on JDK 25) for Part A (`part_a_dos`)
- **Python 3.10+** (verified on Python 3.13) for Part B (`part_b_dfs`) and Part C (`part_c_dwbs`)
- Python packages for Part C: `fastapi`, `uvicorn`, `requests` (`pip install -r source_code/part_c_dwbs/requirements.txt`)

## Quick Start (Running Each System Independently)

### 1. Part A — Distributed Object System (Java RMI)
```powershell
cd source_code\part_a_dos
javac -d out src\dcrms\common\*.java src\dcrms\server\*.java src\dcrms\client\*.java
# Terminal 1 (Server):
java -cp out dcrms.server.FacilityServer
# Terminal 2 (Client - automated demo or interactive CLI):
java -cp out dcrms.client.FacilityClient --demo
java -cp out dcrms.client.FacilityClient
```

### 2. Part B — Distributed File System (TCP Sockets)
```powershell
cd source_code\part_b_dfs
# Terminal 1 (Server):
python server.py --host 0.0.0.0 --port 9100
# Terminal 2 (Automated multi-client demo: Client A uploads, Client B lists & downloads + error cases):
python demo.py --host 127.0.0.1 --port 9100
# Or interactive/CLI usage:
python client.py --host 127.0.0.1 --port 9100 list
python client.py --host 127.0.0.1 --port 9100 upload sample_docs/lab_safety_guidelines.txt --resource LAB-101 --uploader S1001
python client.py --host 127.0.0.1 --port 9100 download lab_safety_guidelines.txt --out client_b_downloads/lab_safety_guidelines.txt
```

### 3. Part C — Distributed Web-based System (FastAPI REST)
```powershell
cd source_code\part_c_dwbs
# Terminal 1 (Server):
python server.py --host 127.0.0.1 --port 8000
# Terminal 2 (API Consumer Client):
python client.py --base-url http://127.0.0.1:8000 --demo
```
OpenAPI/Swagger documentation is available at `http://127.0.0.1:8000/docs` while the server is running.
