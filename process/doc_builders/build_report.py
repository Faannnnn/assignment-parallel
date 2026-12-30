"""
Builds the 8-10 page Technical Report PDF for KK34302 Group Assignment 2.
Reads group metadata from config_group.json and empirical data/charts from
../evaluation_and_testing/results/, renders clean HTML/CSS with inline SVG
architecture diagrams, and exports to PDF via Microsoft Edge headless.
"""

import html
import json
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RESULTS_DIR = HERE.parent / "evaluation_and_testing" / "results"
BUILD_DIR = HERE / "build"
OUT_PDF = ROOT / "submission" / "report" / "KK34302_Assignment2_Technical_Report.pdf"

EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def find_browser() -> str:
    for p in EDGE_PATHS:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Microsoft Edge or Google Chrome not found for PDF export.")


def file_uri(path: Path) -> str:
    return path.resolve().as_uri()


def build_html(cfg: dict, bench: dict) -> str:
    dos_ops = bench["dos"]["operations"]
    dfs_tx = bench["dfs"]["transfers"]
    dwbs_ops = bench["dwbs"]["operations"]
    cm = bench["code_metrics"]

    group_no = html.escape(cfg["group_no"])
    yt_url = html.escape(cfg["youtube_url"])
    date_str = html.escape(cfg["date"])

    member_rows = ""
    reflection_cards = ""
    for idx, m in enumerate(cfg["members"], 1):
        member_rows += f"""
        <tr>
          <td>{idx}</td>
          <td><strong>{html.escape(m['name'])}</strong><br><span class="muted">{html.escape(m['matric'])}</span></td>
          <td>{html.escape(m['role'])}</td>
          <td>{html.escape(m['modules'])}</td>
          <td class="center"><strong>{html.escape(m['contribution_pct'])}</strong></td>
        </tr>"""
        reflection_cards += f"""
        <div class="ref-card">
          <div class="ref-head">{html.escape(m['name'])} ({html.escape(m['matric'])}) — {html.escape(m['role'])}</div>
          <p><strong>Technical Challenge:</strong> {html.escape(m['challenge'])}</p>
          <p><strong>Solution Applied:</strong> {html.escape(m['solution'])}</p>
          <p><strong>Lesson Learned:</strong> {html.escape(m['lesson'])}</p>
        </div>"""

    dfs_rows = ""
    for row in dfs_tx:
        dfs_rows += f"""
        <tr>
          <td><strong>{html.escape(row['label'])}</strong></td>
          <td>{row['bytes']:,}</td>
          <td>{row['upload_avg_ms']:.2f} ms</td>
          <td>{row['download_avg_ms']:.2f} ms</td>
          <td>{row['upload_mbps']:.2f} MiB/s</td>
          <td>{row['download_mbps']:.2f} MiB/s</td>
        </tr>"""

    img_dos = file_uri(RESULTS_DIR / "terminal_dos_demo.png")
    img_dfs = file_uri(RESULTS_DIR / "terminal_dfs_demo.png")
    img_dwbs = file_uri(RESULTS_DIR / "terminal_dwbs_demo.png")
    img_fault = file_uri(RESULTS_DIR / "terminal_fault_demo.png")
    img_chart_lat = file_uri(RESULTS_DIR / "chart_rpc_vs_rest_latency.png")
    img_chart_dfs = file_uri(RESULTS_DIR / "chart_dfs_scaling.png")
    img_chart_loc = file_uri(RESULTS_DIR / "chart_loc_complexity.png")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>KK34302 Assignment 2 Technical Report</title>
<style>
  @page {{
    size: A4;
    margin: 15mm 15mm 16mm 15mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 9.4pt;
    line-height: 1.42;
    color: #1e293b;
    margin: 0;
  }}
  h1, h2, h3, h4 {{ color: #0f172a; margin-top: 0.55em; margin-bottom: 0.28em; }}
  h1 {{ font-size: 18pt; }}
  h2 {{
    font-size: 12.5pt;
    border-bottom: 2px solid #1d4ed8;
    padding-bottom: 3px;
    margin-top: 12px;
    page-break-after: avoid;
  }}
  h3 {{ font-size: 10.3pt; color: #1e40af; margin-top: 8px; page-break-after: avoid; }}
  p {{ margin: 0 0 6px 0; text-align: justify; }}
  ul, ol {{ margin: 3px 0 7px 18px; padding: 0; }}
  li {{ margin-bottom: 2px; }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.4pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
  }}
  pre {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 7.8pt;
    line-height: 1.32;
    background: #0f172a;
    color: #e2e8f0;
    padding: 8px 10px;
    border-radius: 5px;
    margin: 5px 0 8px 0;
    white-space: pre-wrap;
    page-break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 9px 0;
    font-size: 8.4pt;
    page-break-inside: avoid;
  }}
  th, td {{
    border: 1px solid #cbd5e1;
    padding: 4.5px 6px;
    text-align: left;
    vertical-align: top;
  }}
  th {{
    background: #1e3a8a;
    color: #ffffff;
    font-weight: 600;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .center {{ text-align: center; }}
  .muted {{ color: #64748b; font-size: 8pt; }}
  .cover {{
    border: 1.5px solid #cbd5e1;
    border-top: 8px solid #1d4ed8;
    border-radius: 6px;
    padding: 16px 20px;
    background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%);
    margin-bottom: 10px;
  }}
  .badge {{
    display: inline-block;
    background: #dbeafe;
    color: #1e40af;
    font-weight: 700;
    font-size: 8.5pt;
    padding: 3px 9px;
    border-radius: 999px;
    margin-bottom: 6px;
  }}
  .meta-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px 16px;
    margin-top: 8px;
    font-size: 8.8pt;
  }}
  .callout {{
    background: #eff6ff;
    border-left: 4px solid #2563eb;
    padding: 7px 10px;
    margin: 6px 0 8px 0;
    font-size: 8.8pt;
    page-break-inside: avoid;
  }}
  .fig {{
    text-align: center;
    margin: 6px 0 8px 0;
    page-break-inside: avoid;
  }}
  .fig img {{
    max-width: 100%;
    max-height: 210px;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
  }}
  .fig-wide img {{
    max-width: 100%;
    max-height: 162px;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
  }}
  .cap {{
    font-size: 8pt;
    color: #475569;
    margin-top: 3px;
    font-style: italic;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    align-items: start;
  }}
  .ref-card {{
    border: 1px solid #cbd5e1;
    border-left: 4px solid #0d9488;
    border-radius: 4px;
    padding: 6px 9px;
    margin-bottom: 6px;
    background: #f8fafc;
    font-size: 8.5pt;
    page-break-inside: avoid;
  }}
  .ref-head {{
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 3px;
  }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <div class="badge">KK34302 PARALLEL PROGRAMMING AND DISTRIBUTED SYSTEMS • GROUP ASSIGNMENT 2</div>
  <h1>Integrated Distributed Campus Resource Management System (DCRMS)</h1>
  <p style="font-size:10pt;color:#334155;margin-bottom:8px;">
    Design, Implementation, and Empirical Evaluation of Distributed Object (DOS), Distributed File (DFS), and Distributed Web-based (DWBS) Paradigms
  </p>
  <div class="meta-grid">
    <div><strong>Group Number:</strong> {group_no}</div>
    <div><strong>Submission Date:</strong> {date_str}</div>
    <div><strong>Video Demonstration:</strong> <a href="{yt_url}">{yt_url}</a></div>
    <div><strong>Runtime Stack:</strong> Java 25 (RMI) • Python 3.13 (TCP &amp; FastAPI)</div>
  </div>
</div>

<h2>1. Introduction</h2>
<p>
  Modern university campuses rely on shared physical facilities—such as laboratories, lecture halls, seminar rooms, and high-performance computing clusters—alongside digital resources like safety manuals, equipment operating procedures, and floor plans. The <strong>Distributed Campus Resource Management System (DCRMS)</strong> addresses this domain by providing students and staff with network-accessible services to inspect availability, submit reservations, exchange documents, and query catalog metadata over standard Web APIs.
</p>
<p>
  Rather than forcing all workloads into a single monolithic protocol, this assignment investigates three distinct distributed systems paradigms applied to the common DCRMS scenario while keeping each subsystem independently executable and testable:
</p>
<ul>
  <li><strong>Part A — Distributed Object System (DOS):</strong> A Facility Reservation Application built with <strong>Java RMI</strong>, exposing remote object methods and transferring serialized Java domain objects over JRMP.</li>
  <li><strong>Part B — Distributed File System (DFS):</strong> A Distributed Document Repository implemented over <strong>raw TCP sockets</strong> with a custom length-prefixed binary framing protocol, supporting multi-client upload, download, listing, and SHA-256 verification.</li>
  <li><strong>Part C — Distributed Web-based System (DWBS):</strong> A stateless <strong>RESTful HTTP/JSON</strong> Campus Resource Information Service built with <strong>FastAPI</strong>, enforcing standard HTTP semantics and schema validation.</li>
</ul>

<h2>2. Overall System Architecture</h2>
<p>
  Each DCRMS subsystem operates as an autonomous client–server application bound to an independent transport port and protocol stack. This decoupled architecture allows isolated execution, fault injection, and fair empirical benchmarking across paradigms.
</p>

<div class="fig">
  <svg viewBox="0 0 760 225" width="100%" height="155" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
    <defs>
      <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
      </marker>
    </defs>
    <!-- Clients -->
    <rect x="24" y="20" width="175" height="52" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="1.5"/>
    <text x="111" y="42" text-anchor="middle" font-size="11" font-weight="bold" fill="#1e3a8a">DOS Client (Java)</text>
    <text x="111" y="58" text-anchor="middle" font-size="9.5" fill="#334155">FacilityClient.java (RMI Stub)</text>

    <rect x="24" y="88" width="175" height="52" rx="6" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.5"/>
    <text x="111" y="110" text-anchor="middle" font-size="11" font-weight="bold" fill="#4c1d95">DFS Clients A &amp; B (Python)</text>
    <text x="111" y="126" text-anchor="middle" font-size="9.5" fill="#334155">127.0.0.1 &amp; 127.0.0.2 Sockets</text>

    <rect x="24" y="156" width="175" height="52" rx="6" fill="#ccfbf1" stroke="#0d9488" stroke-width="1.5"/>
    <text x="111" y="178" text-anchor="middle" font-size="11" font-weight="bold" fill="#115e59">DWBS API Consumer</text>
    <text x="111" y="194" text-anchor="middle" font-size="9.5" fill="#334155">client.py (HTTP/JSON Requests)</text>

    <!-- Arrows -->
    <line x1="199" y1="46" x2="335" y2="46" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)" marker-start="url(#arr)"/>
    <text x="267" y="39" text-anchor="middle" font-size="9" font-weight="bold" fill="#1e40af">JRMP / Java Serialized</text>

    <line x1="199" y1="114" x2="335" y2="114" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)" marker-start="url(#arr)"/>
    <text x="267" y="107" text-anchor="middle" font-size="9" font-weight="bold" fill="#5b21b6">TCP Binary Stream</text>

    <line x1="199" y1="182" x2="335" y2="182" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)" marker-start="url(#arr)"/>
    <text x="267" y="175" text-anchor="middle" font-size="9" font-weight="bold" fill="#0f766e">Stateless HTTP/1.1 + JSON</text>

    <!-- Servers -->
    <rect x="339" y="20" width="215" height="52" rx="6" fill="#1e3a8a" stroke="#1e40af"/>
    <text x="446" y="41" text-anchor="middle" font-size="11" font-weight="bold" fill="#ffffff">DOS Server + RMI Registry</text>
    <text x="446" y="58" text-anchor="middle" font-size="9.5" fill="#bfdbfe">Port 1099 • FacilityServiceImpl</text>

    <rect x="339" y="88" width="215" height="52" rx="6" fill="#5b21b6" stroke="#4c1d95"/>
    <text x="446" y="109" text-anchor="middle" font-size="11" font-weight="bold" fill="#ffffff">DFS Multi-Threaded TCP Server</text>
    <text x="446" y="126" text-anchor="middle" font-size="9.5" fill="#ddd6fe">Port 9100 • 64 KiB Chunk Framing</text>

    <rect x="339" y="156" width="215" height="52" rx="6" fill="#0f766e" stroke="#115e59"/>
    <text x="446" y="177" text-anchor="middle" font-size="11" font-weight="bold" fill="#ffffff">DWBS FastAPI + Uvicorn</text>
    <text x="446" y="194" text-anchor="middle" font-size="9.5" fill="#ccfbf1">Port 8000 • OpenAPI / JSON</text>

    <!-- State / Storage -->
    <rect x="582" y="20" width="154" height="52" rx="6" fill="#ffffff" stroke="#94a3b8" stroke-dasharray="4 2"/>
    <text x="659" y="42" text-anchor="middle" font-size="10" font-weight="bold" fill="#0f172a">ConcurrentHashMap</text>
    <text x="659" y="57" text-anchor="middle" font-size="8.8" fill="#475569">Facilities &amp; Reservations</text>

    <rect x="582" y="88" width="154" height="52" rx="6" fill="#ffffff" stroke="#94a3b8" stroke-dasharray="4 2"/>
    <text x="659" y="110" text-anchor="middle" font-size="10" font-weight="bold" fill="#0f172a">Repository Disk Store</text>
    <text x="659" y="125" text-anchor="middle" font-size="8.8" fill="#475569">Files + _metadata.json</text>

    <rect x="582" y="156" width="154" height="52" rx="6" fill="#ffffff" stroke="#94a3b8" stroke-dasharray="4 2"/>
    <text x="659" y="178" text-anchor="middle" font-size="10" font-weight="bold" fill="#0f172a">Stateless API State</text>
    <text x="659" y="193" text-anchor="middle" font-size="8.8" fill="#475569">In-Memory Resource Store</text>

    <line x1="554" y1="46" x2="582" y2="46" stroke="#64748b" stroke-width="1.3"/>
    <line x1="554" y1="114" x2="582" y2="114" stroke="#64748b" stroke-width="1.3"/>
    <line x1="554" y1="182" x2="582" y2="182" stroke="#64748b" stroke-width="1.3"/>
  </svg>
  <div class="cap">Figure 1: Overall DCRMS Architecture illustrating three independent distributed paradigms.</div>
</div>

<table>
  <thead>
    <tr>
      <th>Subsystem</th>
      <th>Paradigm</th>
      <th>Technology Stack</th>
      <th>Default Endpoint</th>
      <th>DCRMS Responsibility</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Part A (DOS)</strong></td>
      <td>Distributed Object System</td>
      <td>Java 25 RMI (JRMP)</td>
      <td><code>127.0.0.1:1099</code></td>
      <td>Remote facility availability &amp; object-based reservations</td>
    </tr>
    <tr>
      <td><strong>Part B (DFS)</strong></td>
      <td>Distributed File System</td>
      <td>Python 3 TCP Sockets</td>
      <td><code>0.0.0.0:9100</code></td>
      <td>Campus document upload, listing, and multi-client download</td>
    </tr>
    <tr>
      <td><strong>Part C (DWBS)</strong></td>
      <td>Distributed Web System</td>
      <td>Python FastAPI + Uvicorn</td>
      <td><code>127.0.0.1:8000</code></td>
      <td>Stateless RESTful resource catalog &amp; JSON reservation API</td>
    </tr>
  </tbody>
</table>

<h2>3. Part A: Distributed Object System (DOS) Implementation</h2>
<h3>3.1 Design &amp; Technology Justification</h3>
<p>
  Part A was implemented using <strong>Java RMI</strong> rather than CORBA or gRPC. Java RMI is built natively into the JDK (<code>java.rmi.*</code>), requires no external IDL compiler, and preserves native Java object semantics. Clients invoke methods on a local stub that transparently marshals method arguments and return values over Java Remote Method Protocol (JRMP).
</p>

<h3>3.2 Remote Interface &amp; Serializable Data Transfer Objects</h3>
<p>
  The remote contract <code>dcrms.common.FacilityReservationService</code> extends <code>java.rmi.Remote</code> and declares six remote methods throwing <code>RemoteException</code>: <code>listFacilities()</code>, <code>checkAvailability()</code>, <code>submitReservation()</code>, <code>getReservations()</code>, <code>cancelReservation()</code>, and <code>ping()</code>. Five <code>Serializable</code> DTO classes (<code>Facility</code>, <code>AvailabilityResult</code>, <code>ReservationRequest</code>, <code>ReservationRecord</code>, and <code>ReservationResponse</code>) encapsulate structured campus data across the network boundary.
</p>
<pre>public interface FacilityReservationService extends Remote {{
    String SERVICE_NAME = "DCRMSFacilityService";
    List&lt;Facility&gt; listFacilities() throws RemoteException;
    AvailabilityResult checkAvailability(String facilityId, String date, String timeSlot) throws RemoteException;
    ReservationResponse submitReservation(ReservationRequest request) throws RemoteException;
    List&lt;ReservationRecord&gt; getReservations(String requesterId) throws RemoteException;
    ReservationResponse cancelReservation(String reservationId, String requesterId) throws RemoteException;
}}</pre>

<h3>3.3 Server Synchronization &amp; Client Error Handling</h3>
<p>
  On the server, <code>FacilityServiceImpl</code> extends <code>UnicastRemoteObject</code> and manages facilities (<code>LAB-101</code>, <code>HALL-201</code>, <code>SEM-302</code>, <code>EQP-401</code>, <code>STD-105</code>) inside a <code>LinkedHashMap</code> and reservations inside a <code>ConcurrentHashMap</code>. A dedicated <code>bookingLock</code> prevents race conditions during double-booking checks. <code>FacilityServer</code> creates an embedded RMI registry on port <code>1099</code> via <code>LocateRegistry.createRegistry(port)</code> and binds the service under <code>DCRMSFacilityService</code>.
</p>
<p>
  On the client side, <code>FacilityClient</code> supports both an interactive CLI menu and an automated <code>--demo</code> mode. When the server is unreachable, <code>FacilityClient</code> explicitly catches <code>java.rmi.ConnectException</code>, <code>UnknownHostException</code>, <code>NotBoundException</code>, and <code>RemoteException</code>, outputting actionable diagnostics rather than crashing with an unhandled stack trace.
</p>

<div class="fig">
  <img src="{img_dos}" alt="DOS Java RMI Demo Output">
  <div class="cap">Figure 2: Verified Part A (Java RMI) execution showing serialized object exchange, conflict rejection, and invalid facility handling.</div>
</div>

<div class="page-break"></div>

<h2>4. Part B: Distributed File System (DFS) Implementation</h2>
<h3>4.1 Custom TCP Framing Protocol</h3>
<p>
  Part B implements a Distributed Document Repository over <strong>raw TCP sockets</strong> (<code>socket</code> + <code>threading</code>). Unlike HTTP, raw TCP provides an unstructured byte stream; therefore, <code>protocol.py</code> defines a deterministic message boundary format consisting of a <strong>4-byte unsigned big-endian integer</strong> header length, a UTF-8 JSON control header, and an optional binary payload streamed in 64 KiB chunks.
</p>

<div class="callout">
  <strong>Wire Frame Format:</strong> <code>[4B uint32 header_len]</code> + <code>[JSON Header: action, filename, size, sha256, resource_id, uploader]</code> + <code>[raw payload bytes]</code>. Every uploaded and downloaded file is verified end-to-end using SHA-256 checksums.
</div>

<h3>4.2 Multi-Threaded Server &amp; Security Controls</h3>
<p>
  <code>DocumentRepositoryServer</code> (<code>server.py</code>) binds to <code>0.0.0.0:9100</code> by default and spawns a daemon worker thread per accepted client socket. Concurrent reads and writes to the persistent index (<code>_metadata.json</code>) are serialized via a <code>threading.Lock</code>, and file writes use atomic temporary files (<code>.uploading</code> + <code>os.replace</code>) so partial uploads never corrupt stored documents. To mitigate directory traversal attacks, <code>_validate_filename()</code> rejects empty strings, path separators (<code>/</code>, <code>\\</code>), parent references (<code>..</code>), and enforces a strict alphanumeric regex.
</p>

<h3>4.3 Multi-Endpoint Operation &amp; Error Handling</h3>
<p>
  In <code>demo.py</code>, <strong>Client A</strong> binds to local endpoint <code>127.0.0.1</code> and uploads <code>lab_safety_guidelines.txt</code> and <code>gpu_cluster_SOP.txt</code>. <strong>Client B</strong> connects from a distinct network endpoint (<code>127.0.0.2</code>), executes <code>LIST</code> to discover available repository files, and executes <code>DOWNLOAD</code> into an isolated workspace, confirming identical SHA-256 digests. The client and server systematically handle <code>FILE_NOT_FOUND</code>, <code>INVALID_REQUEST</code> (unknown actions or traversal attempts), <code>INTEGRITY_ERROR</code>, and <code>SERVER_UNAVAILABLE</code> (catching <code>ConnectionRefusedError</code> / <code>TimeoutError</code>).
</p>

<div class="fig">
  <img src="{img_dfs}" alt="DFS TCP Demo Output">
  <div class="cap">Figure 3: Verified Part B (TCP Sockets) multi-client upload/download with SHA-256 integrity verification and error handling.</div>
</div>

<div class="page-break"></div>

<h2>5. Part C: Distributed Web-based System (DWBS) Implementation</h2>
<h3>5.1 Stateless RESTful Architecture</h3>
<p>
  Part C implements a RESTful Campus Resource Information Service using <strong>Python FastAPI</strong> and <strong>Uvicorn</strong>. Every HTTP exchange adheres strictly to REST statelessness: the server maintains zero client session state, cookies, or tokens. Each request carries all context required for processing, and an HTTP middleware injects <code>X-Stateless-Mode: true</code>, a unique per-request UUID <code>X-Request-ID</code>, and <code>Cache-Control: no-store</code> into every response header.
</p>

<h3>5.2 API Endpoints &amp; HTTP Status Semantics</h3>
<table>
  <thead>
    <tr>
      <th>Method &amp; Path</th>
      <th>Purpose</th>
      <th>Success Status</th>
      <th>Error Statuses Handled</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>GET /health</code></td>
      <td>Service liveness probe</td>
      <td><code>200 OK</code></td>
      <td>—</td>
    </tr>
    <tr>
      <td><code>GET /resources</code></td>
      <td>List campus resources (optional <code>?category=</code>, <code>?available=</code>)</td>
      <td><code>200 OK</code></td>
      <td><code>422 Unprocessable Entity</code> (bad query type)</td>
    </tr>
    <tr>
      <td><code>GET /resources/{{id}}</code></td>
      <td>Retrieve metadata &amp; amenities for one resource</td>
      <td><code>200 OK</code></td>
      <td><code>404 Not Found</code> (unknown resource ID)</td>
    </tr>
    <tr>
      <td><code>POST /reservations</code></td>
      <td>Submit stateless JSON reservation request</td>
      <td><code>201 Created</code></td>
      <td><code>400 Bad Request</code>, <code>404 Not Found</code>, <code>409 Conflict</code>, <code>422</code></td>
    </tr>
    <tr>
      <td><code>DELETE /reservations/{{id}}</code></td>
      <td>Cancel an existing reservation</td>
      <td><code>200 OK</code></td>
      <td><code>404 Not Found</code></td>
    </tr>
  </tbody>
</table>

<p>
  Incoming JSON payloads on <code>POST /reservations</code> are validated declaratively by a Pydantic model (<code>ReservationCreate</code>) enforcing ISO date format (<code>YYYY-MM-DD</code>) and minimum field lengths before reaching business logic. A dedicated <code>client.py</code> API consumer built with <code>requests</code> exercises all endpoints, prints formatted JSON responses and stateless headers, and catches <code>requests.ConnectionError</code> when the web server is offline.
</p>

<div class="fig">
  <img src="{img_dwbs}" alt="DWBS FastAPI Demo Output">
  <div class="cap">Figure 4: Verified Part C (FastAPI REST) JSON exchanges showing 200 OK, 201 Created, 409 Conflict, 404 Not Found, and 422 validation errors.</div>
</div>

<div class="page-break"></div>

<h2>6. Testing and Comparative Evaluation (Part D)</h2>
<h3>6.1 Experimental Methodology &amp; Fair Comparison Caveat</h3>
<p>
  All benchmarks were executed on the same Windows workstation (Java 25 HotSpot VM, Python 3.13.3) against live server processes over loopback TCP. Each RPC/API operation was warmed up (5 calls) and measured across <strong>100 invocations</strong>, while DFS file transfers were measured across <strong>5 payload sizes (1 KB to 10 MB)</strong>.
</p>
<div class="callout">
  <strong>Methodological Note on Operation Differences:</strong> Numerical comparisons must distinguish between lightweight RPC/API metadata calls (sub-kilobyte payloads in DOS and DWBS) and bulk binary disk-backed file streaming with SHA-256 hashing in DFS. Comparing raw milliseconds across a 10 MB file upload and a 200-byte JSON GET without payload context would be misleading; hence we evaluate RPC vs. REST latency separately from DFS payload scaling.
</div>

<h3>6.2 Empirical Latency &amp; Throughput Results</h3>
<div class="two-col">
  <div>
    <table>
      <thead>
        <tr>
          <th>System &amp; Operation</th>
          <th>Avg (ms)</th>
          <th>Min (ms)</th>
          <th>Max (ms)</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>DOS: <code>ping()</code></td><td><strong>{dos_ops['ping']['avg_ms']:.3f}</strong></td><td>{dos_ops['ping']['min_ms']:.3f}</td><td>{dos_ops['ping']['max_ms']:.3f}</td></tr>
        <tr><td>DOS: <code>listFacilities()</code></td><td><strong>{dos_ops['listFacilities']['avg_ms']:.3f}</strong></td><td>{dos_ops['listFacilities']['min_ms']:.3f}</td><td>{dos_ops['listFacilities']['max_ms']:.3f}</td></tr>
        <tr><td>DOS: <code>checkAvailability()</code></td><td><strong>{dos_ops['checkAvailability']['avg_ms']:.3f}</strong></td><td>{dos_ops['checkAvailability']['min_ms']:.3f}</td><td>{dos_ops['checkAvailability']['max_ms']:.3f}</td></tr>
        <tr><td>DWBS: <code>GET /resources</code></td><td><strong>{dwbs_ops['GET /resources']['avg_ms']:.3f}</strong></td><td>{dwbs_ops['GET /resources']['min_ms']:.3f}</td><td>{dwbs_ops['GET /resources']['max_ms']:.3f}</td></tr>
        <tr><td>DWBS: <code>GET /resources/LAB-101</code></td><td><strong>{dwbs_ops['GET /resources/LAB-101']['avg_ms']:.3f}</strong></td><td>{dwbs_ops['GET /resources/LAB-101']['min_ms']:.3f}</td><td>{dwbs_ops['GET /resources/LAB-101']['max_ms']:.3f}</td></tr>
        <tr><td>DWBS: <code>POST /reservations</code></td><td><strong>{dwbs_ops['POST /reservations']['avg_ms']:.3f}</strong></td><td>{dwbs_ops['POST /reservations']['min_ms']:.3f}</td><td>{dwbs_ops['POST /reservations']['max_ms']:.3f}</td></tr>
      </tbody>
    </table>
  </div>
  <div>
    <table>
      <thead>
        <tr>
          <th>DFS Size</th>
          <th>Bytes</th>
          <th>Upload</th>
          <th>Download</th>
          <th>Up Rate</th>
          <th>Down Rate</th>
        </tr>
      </thead>
      <tbody>{dfs_rows}</tbody>
    </table>
  </div>
</div>

<div class="fig">
  <img src="{img_chart_lat}" alt="RPC vs REST Latency Chart" style="max-height:148px;">
  <div class="cap">Figure 5: Empirical round-trip latency comparison between Java RMI (DOS) and FastAPI HTTP/JSON (DWBS) across 100 warm requests.</div>
</div>

<div class="fig">
  <img src="{img_chart_dfs}" alt="DFS Scaling Chart" style="max-height:148px;">
  <div class="cap">Figure 6: DFS TCP socket transfer latency and effective throughput scaling from 1 KB to 10 MB.</div>
</div>

<p>
  <strong>Key Performance Insights:</strong> Java RMI achieved ~2.5–3.5× lower per-call latency (<code>0.565–0.603 ms</code>) than FastAPI REST (<code>1.456–2.104 ms</code>) because persistent JRMP binary sockets avoid HTTP header parsing, text-based JSON encoding, and ASGI middleware dispatch per call. Meanwhile, in DFS, small 1 KB transfers are dominated by per-connection TCP handshake and disk metadata flush (~<code>15–19 ms</code>), whereas 10 MB transfers amortize framing overhead and reach <strong>{dfs_tx[-1]['upload_mbps']:.2f} MiB/s upload</strong> and <strong>{dfs_tx[-1]['download_mbps']:.2f} MiB/s download</strong>.
</p>

<h3>6.3 Programming Complexity &amp; Code Metrics</h3>
<div class="two-col">
  <div>
    <table>
      <thead>
        <tr><th>Paradigm</th><th>Files</th><th>Code LOC</th><th>Total Lines</th></tr>
      </thead>
      <tbody>
        <tr><td>DOS (Java RMI)</td><td>{cm['DOS (Java RMI)']['files']}</td><td><strong>{cm['DOS (Java RMI)']['code_lines']}</strong></td><td>{cm['DOS (Java RMI)']['total_lines']}</td></tr>
        <tr><td>DFS (TCP Sockets)</td><td>{cm['DFS (TCP Sockets)']['files']}</td><td><strong>{cm['DFS (TCP Sockets)']['code_lines']}</strong></td><td>{cm['DFS (TCP Sockets)']['total_lines']}</td></tr>
        <tr><td>DWBS (FastAPI REST)</td><td>{cm['DWBS (FastAPI REST)']['files']}</td><td><strong>{cm['DWBS (FastAPI REST)']['code_lines']}</strong></td><td>{cm['DWBS (FastAPI REST)']['total_lines']}</td></tr>
      </tbody>
    </table>
    <p>
      DWBS required the least code (<strong>{cm['DWBS (FastAPI REST)']['code_lines']} LOC</strong>) because FastAPI and Pydantic automate HTTP routing, serialization, and input validation. Java RMI required the most files ({cm['DOS (Java RMI)']['files']}) due to explicit DTO classes and remote interface boilerplate, while TCP DFS required substantial custom framing and integrity code ({cm['DFS (TCP Sockets)']['code_lines']} LOC) despite Python's concise syntax.
    </p>
  </div>
  <div class="fig" style="margin-top:0;">
    <img src="{img_chart_loc}" alt="Code Complexity Chart" style="max-height:175px;">
    <div class="cap">Figure 7: Measured codebase size across the three DCRMS paradigms.</div>
  </div>
</div>

<h3>6.4 Fault Tolerance Evaluation (Server-Stopped Behaviour)</h3>
<p>
  Each server was abruptly terminated while clients issued requests to evaluate failure isolation and recovery:
</p>
<ul>
  <li><strong>DOS (Java RMI):</strong> Client failed cleanly in <strong>{bench['dos']['server_stopped_detection_ms']:.1f} ms</strong> with exit code {bench['dos']['server_stopped_exit_code']}, catching <code>java.rmi.ConnectException</code>. Because RMI stubs reference a specific host/port and registry binding, live stubs become stale across server restarts unless the client re-runs <code>LocateRegistry.getRegistry()</code>.</li>
  <li><strong>DFS (TCP Sockets):</strong> Client raised structured <code>DFSClientError(SERVER_UNAVAILABLE)</code> in <strong>{bench['dfs']['server_stopped_detection_ms']:.1f} ms</strong> (within configured 2 s socket timeout). Mid-transfer crashes are safely isolated because uploads write to <code>.uploading</code> staging files before atomic <code>os.replace()</code>.</li>
  <li><strong>DWBS (FastAPI REST):</strong> Consumer caught <code>requests.ConnectionError / ConnectTimeout</code> cleanly. Because REST requests are completely stateless, clients recover automatically as soon as the server restarts or a load balancer routes traffic to a healthy replica.</li>
</ul>

<div class="fig">
  <img src="{img_fault}" alt="Fault Tolerance Output" style="max-height:185px;">
  <div class="cap">Figure 8: Observed client error outputs when DOS, DFS, and DWBS servers are stopped.</div>
</div>

<h3>6.5 Summary Comparison of Distributed Paradigms</h3>
<table>
  <thead>
    <tr>
      <th>Dimension</th>
      <th>Part A: DOS (Java RMI)</th>
      <th>Part B: DFS (TCP Sockets)</th>
      <th>Part C: DWBS (FastAPI REST)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Programming Complexity</strong></td>
      <td>High–Moderate (remote interface, <code>Serializable</code> DTOs, registry setup)</td>
      <td>High (manual framing, chunking, concurrency locks, path validation)</td>
      <td>Low (declarative routes, automatic JSON &amp; OpenAPI validation)</td>
    </tr>
    <tr>
      <td><strong>Communication Overhead</strong></td>
      <td>Low binary JRMP overhead; tight Java coupling</td>
      <td>Minimal (4-byte length prefix + raw bytes); ideal for bulk files</td>
      <td>Higher per-request HTTP headers + UTF-8 JSON text overhead</td>
    </tr>
    <tr>
      <td><strong>Scalability</strong></td>
      <td>Moderate; stateful registry &amp; JVM thread-per-connection model</td>
      <td>High I/O throughput per node; horizontal scaling needs shared storage</td>
      <td>Highest; stateless HTTP enables trivial horizontal load balancing</td>
    </tr>
    <tr>
      <td><strong>Fault Tolerance</strong></td>
      <td>Explicit <code>RemoteException</code>; stale stubs require re-lookup</td>
      <td>Atomic temp-file uploads + SHA-256 verification; socket retries</td>
      <td>Standard HTTP status codes + stateless idempotent retries</td>
    </tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>7. Individual Contributions and Reflections (Part E)</h2>
<p>
  Every group member contributed directly to software design, implementation, empirical evaluation, and documentation. Table 5 summarizes module ownership, followed by individual technical reflections.
</p>

<table>
  <thead>
    <tr>
      <th>#</th>
      <th>Member Name &amp; Matric</th>
      <th>Primary Role</th>
      <th>Implemented Modules</th>
      <th class="center">Share</th>
    </tr>
  </thead>
  <tbody>{member_rows}</tbody>
</table>

<h3>Individual Technical Reflections</h3>
{reflection_cards}

<h2>8. Conclusion &amp; References</h2>
<p>
  This project successfully designed, implemented, and empirically evaluated three independently executable DCRMS applications across DOS (Java RMI), DFS (TCP Sockets), and DWBS (FastAPI REST). Our test results confirm that no single paradigm dominates every workload: Java RMI offers ultra-low-latency strongly typed RPC (<code>0.565 ms</code>), raw TCP sockets deliver superior multi-megabyte binary throughput (<code>237.28 MiB/s</code>) with custom integrity safeguards, and stateless RESTful HTTP/JSON minimizes development complexity (<code>335 LOC</code>) while maximizing cross-platform interoperability and horizontal scalability.
</p>
<div class="callout">
  <strong>Mandatory Video Demonstration (2–3 Minutes):</strong>
  <a href="{yt_url}">{yt_url}</a>
</div>

<h3>References</h3>
<ol style="font-size:8.5pt;">
  <li>Tanenbaum, A. S., &amp; Van Steen, M. (2023). <em>Distributed Systems</em> (4th ed.). Maarten van Steen.</li>
  <li>Oracle Corporation. (2025). <em>Java Remote Method Invocation (RMI) Specification</em> (JDK 25 Documentation).</li>
  <li>Python Software Foundation. (2025). <em>socket — Low-level networking interface</em>. Python 3.13 Documentation.</li>
  <li>Ramírez, S. (2025). <em>FastAPI Framework Documentation</em>. https://fastapi.tiangolo.com/</li>
  <li>Fielding, R. T. (2000). <em>Architectural Styles and the Design of Network-based Software Architectures</em> (Doctoral dissertation, UC Irvine).</li>
</ol>

</body>
</html>
"""


def count_pdf_pages(pdf_path: Path) -> int:
    data = pdf_path.read_bytes()
    matches = re.findall(rb"/Type\s*/Page\b", data)
    return len(matches)


def main() -> None:
    cfg = json.loads((HERE / "config_group.json").read_text(encoding="utf-8"))
    bench = json.loads((RESULTS_DIR / "benchmark_results.json").read_text(encoding="utf-8"))

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)

    html_path = BUILD_DIR / "report.html"
    html_path.write_text(build_html(cfg, bench), encoding="utf-8")

    browser = find_browser()
    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}",
        file_uri(html_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"PDF generation failed: {proc.stderr}")

    pages = count_pdf_pages(OUT_PDF)
    print(f"Generated Technical Report: {OUT_PDF} ({pages} pages)")
    if not (8 <= pages <= 10):
        print(f"WARNING: Report page count is {pages}, target is 8-10 pages!")


if __name__ == "__main__":
    main()
