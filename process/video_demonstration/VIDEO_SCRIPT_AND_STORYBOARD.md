# KK34302 Group Assignment 2 — Video Demonstration Script (2:30 – 2:50 Minutes)

> **Assignment Requirement (Section 5.4):**
> - **Duration:** 2–3 Minutes (Mandatory)
> - **Must Show:**
>   1. Application structure
>   2. DOS execution (Java RMI)
>   3. DFS file operations (TCP Sockets: upload, list, download across clients)
>   4. DWBS API requests and responses (REST/JSON)
>   5. Error handling (invalid requests, conflicts, file-not-found, server unavailable)
> - **Delivery:** Upload to YouTube as **Unlisted**, then paste the clickable link into `process/doc_builders/config_group.json`, rebuild the Technical Report PDF, and submit the link on ITEL.

---

## Pre-Recording Setup (Do Before Pressing Record)

1. Open **VS Code** or **Windows Terminal** with clean font size (`14–16pt`), dark theme, and zoomed enough to read clearly at 1080p.
2. Open **4 terminal tabs** (or 2 side-by-side panes):
   - Tab 1: `submission\source_code\part_a_dos` (DOS Server & Client)
   - Tab 2: `submission\source_code\part_b_dfs` (DFS Server & Clients)
   - Tab 3: `submission\source_code\part_c_dwbs` (DWBS Server & Client)
   - Tab 4: Clean folder tree view (`tree /F` or VS Code Explorer showing `submission/source_code/`)
3. Pre-compile Java RMI (`compile.bat`) so you don't wait for compilation if you want fast pacing—or show `javac` quickly in 3 seconds.
4. Set screen recorder (OBS Studio / Windows Snipping Tool / Loom) to **1920×1080, 30 fps**, microphone audio on.

---

## Shot-by-Shot Script & Narration

### Scene 1: Intro & Application Structure (0:00 – 0:25 | 25 sec)
- **On Screen:** Show `submission/source_code/` folder structure in VS Code Explorer or terminal (`part_a_dos`, `part_b_dfs`, `part_c_dwbs`). Briefly expand `dcrms/common`, `server.py`, `client.py`.
- **Narration:**
  > "Hello, we are Group `[GroupNo]` presenting our KK34302 Assignment 2: the Distributed Campus Resource Management System, or DCRMS. Here is our project structure divided into three independently executable applications: Part A is a Distributed Object System in Java RMI, Part B is a Distributed File System using Python TCP sockets, and Part C is a stateless RESTful web service built with FastAPI."

---

### Scene 2: Part A — Distributed Object System / Java RMI (0:25 – 1:05 | 40 sec)
- **On Screen (Tab 1):**
  1. Start the RMI server:
     ```powershell
     java -cp out dcrms.server.FacilityServer --host 127.0.0.1 --port 1099
     ```
  2. In a split pane, run the automated demo client:
     ```powershell
     java -cp out dcrms.client.FacilityClient --host 127.0.0.1 --port 1099 --demo
     ```
  3. Point cursor at the printed output: `listFacilities()`, `checkAvailability()`, `submitReservation()` sending a serialized `ReservationRequest`, and the double-booking conflict + invalid facility error handling.
- **Narration:**
  > "First, for Part A, we start the Java RMI server, which binds our `FacilityServiceImpl` remote object to the RMI registry on port 1099. Running the RMI client invokes remote methods over JRMP, transferring serialized Java objects such as `Facility` and `ReservationRequest`. Notice that it checks availability for `LAB-101`, submits a confirmed reservation, and properly rejects a double-booking conflict and an unknown facility ID."

---

### Scene 3: Part B — Distributed File System / TCP Sockets (1:05 – 1:50 | 45 sec)
- **On Screen (Tab 2):**
  1. Start the TCP Document Repository server:
     ```powershell
     python server.py --host 0.0.0.0 --port 9100
     ```
  2. In the second pane, run the multi-client demonstration:
     ```powershell
     python demo.py --host 127.0.0.1 --port 9100
     ```
  3. Highlight:
     - Client A (`127.0.0.1`) uploading `lab_safety_guidelines.txt` and `gpu_cluster_SOP.txt`
     - Client B (`127.0.0.2`) listing files and downloading `lab_safety_guidelines.txt` with `Integrity Match : True` (SHA-256)
     - Error handling: `FILE_NOT_FOUND` and `INVALID_REQUEST` (path traversal blocked).
- **Narration:**
  > "Next, Part B implements a Distributed Document Repository over raw TCP sockets using a length-prefixed JSON header and 64-kilobyte chunked binary streaming. Here, Client A uploads campus guidelines from endpoint 127.0.0.1, and a separate Client B on 127.0.0.2 lists the repository and downloads the same file with matching SHA-256 verification. We also see clean error handling for missing files, unknown actions, and blocked path-traversal requests."

---

### Scene 4: Part C — Distributed Web-based System / FastAPI REST (1:50 – 2:25 | 35 sec)
- **On Screen (Tab 3):**
  1. Start the FastAPI server:
     ```powershell
     python server.py --host 127.0.0.1 --port 8000
     ```
  2. Run the REST API consumer:
     ```powershell
     python client.py --base-url http://127.0.0.1:8000 --demo
     ```
  3. Highlight the `HTTP 200 OK`, `HTTP 201 Created`, `X-Stateless-Mode=true`, JSON payloads, and `409 Conflict`, `404 Not Found`, `422 Unprocessable Entity` responses. (Optionally flash `http://127.0.0.1:8000/docs` in browser for 3 seconds.)
- **Narration:**
  > "Finally, Part C exposes a stateless RESTful Campus Resource Service using FastAPI and JSON. Our API consumer performs `GET /resources`, `GET /resources/LAB-101`, and `POST /reservations` returning HTTP 201 Created alongside stateless correlation headers. Invalid schemas return 422, missing resources return 404, and conflicting time slots return 409 Conflict."

---

### Scene 5: Server-Stopped Fault Tolerance & Closing (2:25 – 2:45 | 20 sec)
- **On Screen:** Press `Ctrl+C` to stop the DOS/DFS/DWBS server in one pane, then re-run one client command (e.g., `java -cp out dcrms.client.FacilityClient --demo` or `python client.py resources`) to show the clean `Server unavailable` / `SERVER_UNAVAILABLE` exception message without crashing unhandled.
- **Narration:**
  > "To verify fault tolerance when a server stops, we terminate the server and re-run the clients. Each client catches the connection failure cleanly—handling Java RMI `ConnectException`, TCP `ConnectionRefusedError`, and HTTP `ConnectionError` gracefully. Thank you for watching."

---

## Post-Recording Checklist
- [ ] Total runtime is between **2:00 and 3:00** (aim for ~2:40).
- [ ] Text in terminal is crisp and readable.
- [ ] Uploaded to YouTube as **Unlisted**.
- [ ] Link updated in `process/doc_builders/config_group.json` and report rebuilt so the clickable link appears in the PDF report!
