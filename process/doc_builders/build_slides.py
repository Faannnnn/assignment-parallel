"""
Builds the 10-15 slide Presentation Deck (13 slides) in BOTH:
  - submission/slides/KK34302_Assignment2_Presentation.pptx (editable PowerPoint)
  - submission/slides/KK34302_Assignment2_Presentation.pdf  (exact 16:9 PDF)
"""

import html
import json
import os
import re
import subprocess
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RESULTS_DIR = HERE.parent / "evaluation_and_testing" / "results"
BUILD_DIR = HERE / "build"
SLIDES_DIR = ROOT / "submission" / "slides"
OUT_PPTX = SLIDES_DIR / "KK34302_Assignment2_Presentation.pptx"
OUT_PDF = SLIDES_DIR / "KK34302_Assignment2_Presentation.pdf"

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


def build_pptx(cfg: dict, bench: dict) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(15, 23, 42)
    BLUE = RGBColor(37, 99, 235)
    TEAL = RGBColor(13, 148, 136)
    PURPLE = RGBColor(124, 58, 237)
    SLATE = RGBColor(71, 85, 105)
    LIGHT = RGBColor(248, 250, 252)
    WHITE = RGBColor(255, 255, 255)
    BORDER = RGBColor(203, 213, 225)

    dos_ops = bench["dos"]["operations"]
    dfs_tx = bench["dfs"]["transfers"]
    dwbs_ops = bench["dwbs"]["operations"]
    cm = bench["code_metrics"]

    def add_header(slide, title: str, tag: str, page_num: int, accent=BLUE):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()

        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.06))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = accent
        stripe.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.16), Inches(10.5), Inches(0.65))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = WHITE

        tbox = slide.shapes.add_textbox(Inches(10.8), Inches(0.28), Inches(2.0), Inches(0.4))
        tp = tbox.text_frame.paragraphs[0]
        tp.text = f"{tag}  |  {page_num}/13"
        tp.font.size = Pt(12)
        tp.font.bold = True
        tp.font.color.rgb = RGBColor(148, 163, 184)

    def add_bullets(slide, left, top, width, height, items, font_size=15):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"•  {item}"
            p.font.size = Pt(font_size)
            p.font.color.rgb = NAVY
            p.space_after = Pt(8)

    def add_card(slide, left, top, width, height, title, body_lines, accent=BLUE):
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT
        box.line.color.rgb = BORDER

        top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = accent
        top_bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.18), Inches(width - 0.4), Inches(height - 0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.size = Pt(16)
        p0.font.bold = True
        p0.font.color.rgb = accent
        p0.space_after = Pt(6)
        for ln in body_lines:
            p = tf.add_paragraph()
            p.text = ln
            p.font.size = Pt(13)
            p.font.color.rgb = SLATE
            p.space_after = Pt(4)

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.25), Inches(7.5))
    acc.fill.solid()
    acc.fill.fore_color.rgb = BLUE
    acc.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.2), Inches(11.4), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "KK34302 PARALLEL PROGRAMMING & DISTRIBUTED SYSTEMS • GROUP ASSIGNMENT 2"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = RGBColor(96, 165, 250)
    p.space_after = Pt(16)

    p2 = tf.add_paragraph()
    p2.text = "Integrated Distributed Campus Resource Management System (DCRMS)"
    p2.font.size = Pt(36)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.space_after = Pt(18)

    p3 = tf.add_paragraph()
    p3.text = "Comparative Design & Empirical Evaluation of DOS (Java RMI), DFS (TCP Sockets), and DWBS (FastAPI REST)"
    p3.font.size = Pt(18)
    p3.font.color.rgb = RGBColor(203, 213, 225)
    p3.space_after = Pt(28)

    members_str = "  |  ".join([f"{m['name']} ({m['matric']})" for m in cfg["members"]])
    p4 = tf.add_paragraph()
    p4.text = f"Group: {cfg['group_no']}   •   Date: {cfg['date']}"
    p4.font.size = Pt(15)
    p4.font.bold = True
    p4.font.color.rgb = RGBColor(110, 231, 183)
    p4.space_after = Pt(8)

    p5 = tf.add_paragraph()
    p5.text = members_str
    p5.font.size = Pt(13)
    p5.font.color.rgb = RGBColor(226, 232, 240)

    # Slide 2: Objectives & Scenario
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Assignment Scenario & Objectives", "OVERVIEW", 2)
    add_card(
        s2, 0.6, 1.4, 5.8, 5.5,
        "Campus Resource Scenario (DCRMS)",
        [
            "Universities manage shared physical rooms, labs, equipment, and digital documents.",
            "Students & staff require reliable remote access to:",
            "  1. Check campus facility availability & submit bookings",
            "  2. Upload, list, and download resource documents",
            "  3. Query resource catalogs via stateless Web APIs",
            "Each subsystem remains independently executable & testable.",
        ],
        accent=BLUE,
    )
    add_card(
        s2, 6.8, 1.4, 5.9, 5.5,
        "Core Engineering Objectives",
        [
            "Implement three distinct distributed paradigms (DOS, DFS, DWBS).",
            "Apply network communication protocols: JRMP, raw TCP, HTTP/JSON.",
            "Enforce structured error handling & server-unavailable resilience.",
            "Benchmark latency, payload scaling, and complexity empirically.",
            "Demonstrate working code, evaluation, and team contributions.",
        ],
        accent=TEAL,
    )

    # Slide 3: Overall Architecture
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Overall System Architecture", "ARCHITECTURE", 3)
    add_card(
        s3, 0.6, 1.5, 3.8, 5.2,
        "Part A: DOS (Java RMI)",
        [
            "Endpoint: 127.0.0.1:1099",
            "Transport: JRMP over TCP",
            "Data: Java Serializable DTOs",
            "Interface: FacilityReservationService",
            "Server: FacilityServer + Registry",
            "State: ConcurrentHashMap + Lock",
        ],
        accent=BLUE,
    )
    add_card(
        s3, 4.75, 1.5, 3.8, 5.2,
        "Part B: DFS (TCP Sockets)",
        [
            "Endpoint: 0.0.0.0:9100",
            "Transport: Raw TCP + Threading",
            "Data: 4B Len + JSON + 64KB Binary",
            "Operations: UPLOAD, DOWNLOAD, LIST",
            "Integrity: SHA-256 verification",
            "State: Disk Store + _metadata.json",
        ],
        accent=PURPLE,
    )
    add_card(
        s3, 8.9, 1.5, 3.8, 5.2,
        "Part C: DWBS (FastAPI REST)",
        [
            "Endpoint: 127.0.0.1:8000",
            "Transport: Stateless HTTP/1.1",
            "Data: UTF-8 JSON + Pydantic",
            "Routes: /resources, /reservations",
            "Headers: X-Stateless-Mode=true",
            "Docs: Auto OpenAPI at /docs",
        ],
        accent=TEAL,
    )

    # Slide 4: Part A DOS Design
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Part A: Distributed Object System (Java RMI)", "DOS DESIGN", 4, BLUE)
    add_bullets(
        s4, 0.7, 1.4, 6.0, 5.4,
        [
            "Technology Choice: Java RMI (JDK 25) — native stub marshaling without external IDL compilation.",
            "Remote Interface: FacilityReservationService extends Remote with 6 methods throwing RemoteException.",
            "Serialized DTOs: Facility, AvailabilityResult, ReservationRequest, ReservationRecord, ReservationResponse.",
            "Concurrency Guard: Synchronized bookingLock prevents double-booking race conditions on identical date/slots.",
            "Fault Handling: Explicitly catches ConnectException, NotBoundException, UnknownHostException, and RemoteException.",
        ],
        font_size=15,
    )
    add_card(
        s4, 7.0, 1.4, 5.7, 5.3,
        "Communication Mechanism (JRMP)",
        [
            "1. FacilityServer creates RMI Registry on port 1099.",
            "2. UnicastRemoteObject exports stub and rebinds 'DCRMSFacilityService'.",
            "3. FacilityClient looks up stub via LocateRegistry.getRegistry().",
            "4. Client passes serialized ReservationRequest object over TCP.",
            "5. Server deserializes, validates slot, returns ReservationResponse.",
        ],
        accent=BLUE,
    )

    # Slide 5: Part A Execution Results
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Part A: DOS Execution & Error Handling Results", "DOS RESULTS", 5, BLUE)
    s5.shapes.add_picture(str(RESULTS_DIR / "terminal_dos_demo.png"), Inches(0.6), Inches(1.25), width=Inches(7.7))
    add_card(
        s5, 8.55, 1.3, 4.2, 5.6,
        "Verified Behaviours",
        [
            "Listed 5 campus facilities via serialized List<Facility>.",
            "Checked availability & booked LAB-101 (RES-1002 CONFIRMED).",
            "Rejected duplicate booking conflict cleanly.",
            "Handled unknown facility UNKNOWN-999 gracefully.",
            "Cancelled reservation & verified ConnectException when offline.",
        ],
        accent=BLUE,
    )

    # Slide 6: Part B DFS Design
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Part B: Distributed File System (TCP Sockets)", "DFS DESIGN", 6, PURPLE)
    add_bullets(
        s6, 0.7, 1.4, 6.0, 5.4,
        [
            "Custom Wire Framing: [4-byte uint32 length][UTF-8 JSON header][64 KiB chunked binary payload].",
            "Concurrent Server: Multi-threaded socket accept loop with Lock-protected metadata index.",
            "Atomic Persistence: Uploads stream to .uploading temp files before atomic os.replace().",
            "Security & Integrity: Strict filename regex blocks path traversal (../) + end-to-end SHA-256 verification.",
            "Multi-Endpoint Proof: Client A (127.0.0.1) uploads; Client B (127.0.0.2) lists & retrieves.",
        ],
        font_size=15,
    )
    add_card(
        s6, 7.0, 1.4, 5.7, 5.3,
        "Handled Error Conditions",
        [
            "FILE_NOT_FOUND: Missing repository files return structured JSON error frame.",
            "INVALID_REQUEST: Blocks unknown actions and '../../secret.txt' traversal.",
            "INTEGRITY_ERROR: Rejects corrupted transfers if SHA-256 mismatches.",
            "SERVER_UNAVAILABLE: Catches ConnectionRefusedError / TimeoutError cleanly.",
        ],
        accent=PURPLE,
    )

    # Slide 7: Part B Execution Results
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Part B: DFS Multi-Client & Error Results", "DFS RESULTS", 7, PURPLE)
    s7.shapes.add_picture(str(RESULTS_DIR / "terminal_dfs_demo.png"), Inches(0.6), Inches(1.25), width=Inches(7.7))
    add_card(
        s7, 8.55, 1.3, 4.2, 5.6,
        "Verified Behaviours",
        [
            "Client A (127.0.0.1) uploaded lab_safety_guidelines.txt & gpu_cluster_SOP.txt.",
            "Client B (127.0.0.2) listed files and downloaded lab_safety_guidelines.txt.",
            "SHA-256 Integrity Match: True.",
            "Caught FILE_NOT_FOUND, blocked path traversal, and caught SERVER_UNAVAILABLE.",
        ],
        accent=PURPLE,
    )

    # Slide 8: Part C DWBS Design
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Part C: Distributed Web-based System (FastAPI REST)", "DWBS DESIGN", 8, TEAL)
    add_bullets(
        s8, 0.7, 1.4, 6.0, 5.4,
        [
            "Stateless Architecture: Zero session cookies; middleware sets X-Stateless-Mode=true & X-Request-ID.",
            "Endpoints: GET /resources, GET /resources/{id}, POST /reservations, GET /reservations, DELETE /reservations/{id}.",
            "Schema Validation: Pydantic enforces ISO dates (YYYY-MM-DD) & field lengths automatically (HTTP 422).",
            "Semantic Status Codes: 200 OK, 201 Created, 400 Bad Request, 404 Not Found, 409 Conflict.",
            "API Consumer: Python requests client handles JSON exchanges and ConnectionError offline.",
        ],
        font_size=15,
    )
    add_card(
        s8, 7.0, 1.4, 5.7, 5.3,
        "REST Resource Mapping",
        [
            "GET /resources -> 200 OK (filterable catalog JSON)",
            "GET /resources/LAB-101 -> 200 OK (resource amenities)",
            "GET /resources/UNKNOWN -> 404 Not Found",
            "POST /reservations -> 201 Created (or 409 Conflict)",
            "Invalid JSON payload -> 422 Unprocessable Entity",
        ],
        accent=TEAL,
    )

    # Slide 9: Part C Execution Results
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Part C: DWBS API Consumer Execution Results", "DWBS RESULTS", 9, TEAL)
    s9.shapes.add_picture(str(RESULTS_DIR / "terminal_dwbs_demo.png"), Inches(0.6), Inches(1.25), width=Inches(7.7))
    add_card(
        s9, 8.55, 1.3, 4.2, 5.6,
        "Verified Behaviours",
        [
            "All HTTP status codes verified: 200, 201, 409, 404, 422.",
            "Stateless response headers confirmed on every call.",
            "Automatic OpenAPI docs served at /docs.",
            "Clean ConnectionError handling when server stopped.",
        ],
        accent=TEAL,
    )

    # Slide 10: Empirical Performance Evaluation
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Empirical Performance Evaluation (Part D)", "BENCHMARKS", 10, BLUE)
    s10.shapes.add_picture(str(RESULTS_DIR / "chart_rpc_vs_rest_latency.png"), Inches(0.5), Inches(1.3), width=Inches(6.1))
    s10.shapes.add_picture(str(RESULTS_DIR / "chart_dfs_scaling.png"), Inches(6.75), Inches(1.3), width=Inches(6.1))
    add_card(
        s10, 0.5, 4.8, 12.33, 2.25,
        "Key Empirical Findings (Accounting for Operation Differences)",
        [
            f"DOS RMI ({dos_ops['listFacilities']['avg_ms']:.3f} ms) is ~2.7x faster than DWBS REST ({dwbs_ops['GET /resources']['avg_ms']:.3f} ms) for small metadata calls due to persistent binary JRMP vs. HTTP/JSON parsing.",
            f"DFS 1 KB transfers take ~{dfs_tx[0]['upload_avg_ms']:.1f} ms (TCP setup + disk flush), while 10 MB transfers amortize overhead and reach {dfs_tx[-1]['upload_mbps']:.1f} MiB/s upload & {dfs_tx[-1]['download_mbps']:.1f} MiB/s download.",
        ],
        accent=BLUE,
    )

    # Slide 11: Paradigm Comparison & Complexity
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Paradigm Comparison & Implementation Complexity", "EVALUATION", 11, BLUE)
    s11.shapes.add_picture(str(RESULTS_DIR / "chart_loc_complexity.png"), Inches(0.5), Inches(1.3), width=Inches(5.8))
    add_card(
        s11, 6.5, 1.3, 6.3, 5.7,
        "Comparative Trade-Off Summary",
        [
            f"Complexity: DWBS ({cm['DWBS (FastAPI REST)']['code_lines']} LOC) < DFS ({cm['DFS (TCP Sockets)']['code_lines']} LOC) < DOS ({cm['DOS (Java RMI)']['code_lines']} LOC).",
            "Overhead: TCP raw stream < Java JRMP binary < HTTP/1.1 + JSON text.",
            "Scalability: DWBS scales horizontally best via stateless load balancing.",
            "Interoperability: DWBS (any HTTP client) > DFS (JSON+TCP) > DOS (JVM-only).",
            "Best Fit: DOS for typed enterprise RPC, DFS for large files, DWBS for open APIs.",
        ],
        accent=TEAL,
    )

    # Slide 12: Fault Tolerance & Challenges
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "Fault Tolerance & Technical Challenges", "RESILIENCE", 12, PURPLE)
    s12.shapes.add_picture(str(RESULTS_DIR / "terminal_fault_demo.png"), Inches(0.55), Inches(1.3), width=Inches(6.6))
    add_card(
        s12, 7.35, 1.3, 5.45, 5.7,
        "Challenges & Solutions",
        [
            "DOS Stub Staleness: Server stops trigger ConnectException (194 ms); resolved via graceful diagnostics & registry re-lookup.",
            "TCP Stream Framing: Solved fragmentation with 4B length prefix + exact-byte recv loop + .uploading staging files.",
            "Stateless API Validation: Enforced Pydantic schema + 409 Conflict locks without server sessions.",
            "Fair Benchmarking: Separated small RPC/API latency from multi-MB DFS disk/network streaming.",
        ],
        accent=PURPLE,
    )

    # Slide 13: Group Contributions & Conclusion
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "Team Contributions, Video Demo & Conclusion", "CONCLUSION", 13, TEAL)
    contrib_lines = [
        f"{m['name']} ({m['matric']}) — {m['role']} [{m['contribution_pct']}]"
        for m in cfg["members"]
    ]
    add_card(s13, 0.6, 1.35, 12.1, 3.0, "Group Contribution Summary", contrib_lines, accent=BLUE)
    add_card(
        s13, 0.6, 4.55, 12.1, 2.45,
        "Conclusion & Mandatory Video Demonstration",
        [
            "All three DCRMS subsystems run independently, handle invalid/offline faults cleanly, and were empirically benchmarked.",
            "DOS optimizes typed low-latency RPC, DFS maximizes bulk binary throughput, and DWBS maximizes interoperability & scalability.",
            f"Video Demonstration (YouTube Unlisted): {cfg['youtube_url']}",
        ],
        accent=TEAL,
    )

    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Generated PowerPoint Deck: {OUT_PPTX} (13 slides)")


def build_slides_pdf(cfg: dict, bench: dict) -> None:
    """Build a crisp 13-slide 16:9 PDF deck via Edge headless."""
    dos_ops = bench["dos"]["operations"]
    dfs_tx = bench["dfs"]["transfers"]
    dwbs_ops = bench["dwbs"]["operations"]
    cm = bench["code_metrics"]

    def uri(name: str) -> str:
        return (RESULTS_DIR / name).resolve().as_uri()

    yt_url = html.escape(cfg["youtube_url"])
    group_no = html.escape(cfg["group_no"])
    date_str = html.escape(cfg["date"])
    members_pills = " &nbsp;•&nbsp; ".join(
        f"{html.escape(m['name'])} ({html.escape(m['matric'])})" for m in cfg["members"]
    )

    contrib_rows = "".join(
        f"<tr><td><strong>{html.escape(m['name'])}</strong> ({html.escape(m['matric'])})</td>"
        f"<td>{html.escape(m['role'])}</td><td>{html.escape(m['modules'])}</td>"
        f"<td style='text-align:center'><strong>{html.escape(m['contribution_pct'])}</strong></td></tr>"
        for m in cfg["members"]
    )

    html_doc = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  @page {{ size: 13.333in 7.5in; margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", Arial, sans-serif; color: #0f172a; }}
  .slide {{
    width: 13.333in; height: 7.5in; position: relative; overflow: hidden;
    page-break-after: always; background: #ffffff;
  }}
  .slide:last-child {{ page-break-after: auto; }}
  .cover {{ background: #0f172a; color: #ffffff; padding: 0.9in 1.0in; border-left: 0.25in solid #2563eb; }}
  .hdr {{
    height: 0.92in; background: #0f172a; color: #ffffff; padding: 0.22in 0.55in;
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 0.06in solid #2563eb;
  }}
  .hdr.purple {{ border-bottom-color: #7c3aed; }}
  .hdr.teal {{ border-bottom-color: #0d9488; }}
  .hdr h2 {{ margin: 0; font-size: 24pt; }}
  .hdr .tag {{ color: #94a3b8; font-size: 12pt; font-weight: 700; }}
  .body {{ padding: 0.35in 0.55in; height: 6.5in; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.35in; height: 100%; }}
  .grid3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.3in; height: 100%; }}
  .card {{
    background: #f8fafc; border: 1.5px solid #cbd5e1; border-top: 6px solid #2563eb;
    border-radius: 10px; padding: 0.25in 0.3in;
  }}
  .card.purple {{ border-top-color: #7c3aed; }}
  .card.teal {{ border-top-color: #0d9488; }}
  .card h3 {{ margin: 0 0 10px 0; font-size: 16pt; color: #1e40af; }}
  .card.purple h3 {{ color: #6d28d9; }}
  .card.teal h3 {{ color: #0f766e; }}
  ul {{ margin: 6px 0 0 22px; padding: 0; font-size: 14pt; line-height: 1.55; }}
  li {{ margin-bottom: 8px; }}
  .shot {{ width: 100%; border: 1.5px solid #cbd5e1; border-radius: 8px; max-height: 5.5in; object-fit: contain; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13pt; margin-top: 8px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 8px 10px; text-align: left; }}
  th {{ background: #1e3a8a; color: #fff; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
</style>
</head>
<body>

<div class="slide cover">
  <div style="color:#60a5fa;font-weight:700;font-size:14pt;letter-spacing:1px;margin-bottom:22px;">
    KK34302 PARALLEL PROGRAMMING &amp; DISTRIBUTED SYSTEMS • GROUP ASSIGNMENT 2
  </div>
  <h1 style="font-size:38pt;line-height:1.15;margin:0 0 20px 0;">
    Integrated Distributed Campus Resource Management System (DCRMS)
  </h1>
  <p style="font-size:18pt;color:#cbd5e1;margin:0 0 42px 0;">
    Comparative Design &amp; Empirical Evaluation of DOS (Java RMI), DFS (TCP Sockets), and DWBS (FastAPI REST)
  </p>
  <div style="font-size:15pt;color:#6ee7b7;font-weight:700;margin-bottom:10px;">
    Group: {group_no} &nbsp;&nbsp;|&nbsp;&nbsp; Date: {date_str}
  </div>
  <div style="font-size:13.5pt;color:#e2e8f0;">{members_pills}</div>
</div>

<div class="slide">
  <div class="hdr"><h2>Assignment Scenario &amp; Objectives</h2><span class="tag">OVERVIEW | 2/13</span></div>
  <div class="body"><div class="grid2">
    <div class="card"><h3>Campus Resource Scenario (DCRMS)</h3><ul>
      <li>Manages shared campus labs, lecture halls, equipment, and digital documents.</li>
      <li>Supports facility availability queries and reservations.</li>
      <li>Provides document upload, listing, and multi-client download.</li>
      <li>Exposes stateless Web APIs for campus resource catalogs.</li>
      <li>All three subsystems run independently and deterministically.</li>
    </ul></div>
    <div class="card teal"><h3>Core Engineering Objectives</h3><ul>
      <li>Implement three distinct paradigms: DOS, DFS, and DWBS.</li>
      <li>Apply Java RMI (JRMP), raw TCP framing, and RESTful HTTP/JSON.</li>
      <li>Verify fault handling across invalid inputs and server shutdowns.</li>
      <li>Benchmark latency, file-size scaling, and complexity empirically.</li>
      <li>Document individual contributions and video demonstration.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr"><h2>Overall System Architecture</h2><span class="tag">ARCHITECTURE | 3/13</span></div>
  <div class="body"><div class="grid3">
    <div class="card"><h3>Part A: DOS (Java RMI)</h3><ul>
      <li>Endpoint: <code>127.0.0.1:1099</code></li>
      <li>Protocol: JRMP over TCP</li>
      <li>Transfer: Java <code>Serializable</code> DTOs</li>
      <li>Service: <code>FacilityReservationService</code></li>
      <li>State: <code>ConcurrentHashMap</code> + Lock</li>
    </ul></div>
    <div class="card purple"><h3>Part B: DFS (TCP Sockets)</h3><ul>
      <li>Endpoint: <code>0.0.0.0:9100</code></li>
      <li>Protocol: Custom 4B Len + JSON + Binary</li>
      <li>Streaming: 64 KiB chunks</li>
      <li>Security: Regex guard + SHA-256</li>
      <li>State: Disk Store + <code>_metadata.json</code></li>
    </ul></div>
    <div class="card teal"><h3>Part C: DWBS (FastAPI REST)</h3><ul>
      <li>Endpoint: <code>127.0.0.1:8000</code></li>
      <li>Protocol: Stateless HTTP/1.1 + JSON</li>
      <li>Validation: Pydantic v2 models</li>
      <li>Headers: <code>X-Stateless-Mode=true</code></li>
      <li>Docs: OpenAPI at <code>/docs</code></li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr"><h2>Part A: Distributed Object System (Java RMI)</h2><span class="tag">DOS DESIGN | 4/13</span></div>
  <div class="body"><div class="grid2">
    <div class="card"><h3>Remote Interface &amp; DTOs</h3><ul>
      <li><code>FacilityReservationService</code> extends <code>Remote</code> with 6 methods.</li>
      <li>5 <code>Serializable</code> DTOs transfer structured Java objects cleanly.</li>
      <li>Chosen over CORBA/gRPC for native JDK 25 integration with zero external IDL dependencies.</li>
      <li><code>bookingLock</code> prevents double-booking race conditions.</li>
    </ul></div>
    <div class="card"><h3>Communication &amp; Resilience</h3><ul>
      <li><code>FacilityServer</code> creates RMI Registry and binds <code>DCRMSFacilityService</code>.</li>
      <li><code>FacilityClient</code> invokes methods transparently via stub.</li>
      <li>Explicitly catches <code>ConnectException</code>, <code>NotBoundException</code>, and <code>RemoteException</code> when server stops.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr"><h2>Part A: DOS Execution &amp; Error Handling Results</h2><span class="tag">DOS RESULTS | 5/13</span></div>
  <div class="body"><div class="grid2" style="grid-template-columns:1.55fr 1fr;">
    <div><img class="shot" src="{uri('terminal_dos_demo.png')}"></div>
    <div class="card"><h3>Verified Behaviours</h3><ul>
      <li><code>listFacilities()</code> returned 5 serialized facilities.</li>
      <li><code>submitReservation()</code> confirmed <code>RES-1002</code> for <code>LAB-101</code>.</li>
      <li>Double-booking conflict rejected cleanly.</li>
      <li>Unknown facility <code>UNKNOWN-999</code> flagged gracefully.</li>
      <li><code>ConnectException</code> handled cleanly when server stopped.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr purple"><h2>Part B: Distributed File System (TCP Sockets)</h2><span class="tag">DFS DESIGN | 6/13</span></div>
  <div class="body"><div class="grid2">
    <div class="card purple"><h3>Custom TCP Framing Protocol</h3><ul>
      <li>Wire format: <code>[4B uint32 len][JSON header][binary payload]</code>.</li>
      <li>Multi-threaded server handles concurrent TCP clients.</li>
      <li>Atomic uploads via <code>.uploading</code> staging + <code>os.replace()</code>.</li>
      <li>SHA-256 verification guarantees end-to-end byte integrity.</li>
    </ul></div>
    <div class="card purple"><h3>Multi-Endpoint &amp; Errors</h3><ul>
      <li>Client A (<code>127.0.0.1</code>) uploads; Client B (<code>127.0.0.2</code>) lists &amp; downloads.</li>
      <li><code>FILE_NOT_FOUND</code> for missing documents.</li>
      <li><code>INVALID_REQUEST</code> blocks unknown actions &amp; <code>../</code> traversal.</li>
      <li><code>SERVER_UNAVAILABLE</code> caught on refused/timed-out sockets.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr purple"><h2>Part B: DFS Multi-Client &amp; Error Results</h2><span class="tag">DFS RESULTS | 7/13</span></div>
  <div class="body"><div class="grid2" style="grid-template-columns:1.55fr 1fr;">
    <div><img class="shot" src="{uri('terminal_dfs_demo.png')}"></div>
    <div class="card purple"><h3>Verified Behaviours</h3><ul>
      <li>Client A uploaded two campus documents from <code>127.0.0.1</code>.</li>
      <li>Client B retrieved files from <code>127.0.0.2</code>.</li>
      <li>SHA-256 checksums matched identically (<code>True</code>).</li>
      <li>Verified <code>FILE_NOT_FOUND</code>, traversal block, and offline error.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr teal"><h2>Part C: Distributed Web-based System (FastAPI REST)</h2><span class="tag">DWBS DESIGN | 8/13</span></div>
  <div class="body"><div class="grid2">
    <div class="card teal"><h3>Stateless REST Architecture</h3><ul>
      <li>Zero session state; middleware attaches <code>X-Stateless-Mode: true</code> and <code>X-Request-ID</code>.</li>
      <li>Endpoints: <code>GET /resources</code>, <code>GET /resources/{{id}}</code>, <code>POST /reservations</code>, <code>DELETE /reservations/{{id}}</code>.</li>
      <li>Pydantic v2 validates JSON schemas automatically.</li>
    </ul></div>
    <div class="card teal"><h3>HTTP Status Semantics</h3><ul>
      <li><code>200 OK</code> &amp; <code>201 Created</code> for successful reads/bookings.</li>
      <li><code>404 Not Found</code> for unknown resource/reservation IDs.</li>
      <li><code>409 Conflict</code> for duplicate slot reservations.</li>
      <li><code>422 Unprocessable Entity</code> for malformed JSON inputs.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr teal"><h2>Part C: DWBS API Consumer Execution Results</h2><span class="tag">DWBS RESULTS | 9/13</span></div>
  <div class="body"><div class="grid2" style="grid-template-columns:1.55fr 1fr;">
    <div><img class="shot" src="{uri('terminal_dwbs_demo.png')}"></div>
    <div class="card teal"><h3>Verified Behaviours</h3><ul>
      <li>Exercised <code>GET /resources</code> &amp; <code>GET /resources/LAB-101</code> (200).</li>
      <li>Created reservation via <code>POST /reservations</code> (201).</li>
      <li>Triggered <code>409 Conflict</code>, <code>404 Not Found</code>, and <code>422</code> validation.</li>
      <li>Handled <code>ConnectionError</code> cleanly when offline.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr"><h2>Empirical Performance Evaluation (Part D)</h2><span class="tag">BENCHMARKS | 10/13</span></div>
  <div class="body">
    <div class="grid2" style="height:3.6in;">
      <div><img class="shot" src="{uri('chart_rpc_vs_rest_latency.png')}" style="max-height:3.4in;"></div>
      <div><img class="shot" src="{uri('chart_dfs_scaling.png')}" style="max-height:3.4in;"></div>
    </div>
    <div class="card" style="margin-top:0.15in;">
      <h3>Operation-Aware Interpretation</h3>
      <ul style="font-size:13pt;margin-top:4px;">
        <li><strong>DOS vs. DWBS (Small Metadata Calls):</strong> Java RMI ({dos_ops['listFacilities']['avg_ms']:.3f} ms) is ~2.7× faster than FastAPI REST ({dwbs_ops['GET /resources']['avg_ms']:.3f} ms) due to persistent binary JRMP vs. HTTP/JSON parsing.</li>
        <li><strong>DFS Scaling (Bulk Disk+Network I/O):</strong> 1 KB takes ~{dfs_tx[0]['upload_avg_ms']:.1f} ms (connection + metadata flush), while 10 MB reaches <strong>{dfs_tx[-1]['upload_mbps']:.1f} MiB/s upload</strong> &amp; <strong>{dfs_tx[-1]['download_mbps']:.1f} MiB/s download</strong>.</li>
      </ul>
    </div>
  </div>
</div>

<div class="slide">
  <div class="hdr"><h2>Paradigm Comparison &amp; Implementation Complexity</h2><span class="tag">EVALUATION | 11/13</span></div>
  <div class="body"><div class="grid2" style="grid-template-columns:1fr 1.25fr;">
    <div><img class="shot" src="{uri('chart_loc_complexity.png')}" style="max-height:4.4in;"></div>
    <div class="card teal"><h3>Comparative Matrix</h3>
      <table>
        <thead><tr><th>Metric</th><th>DOS (RMI)</th><th>DFS (TCP)</th><th>DWBS (REST)</th></tr></thead>
        <tbody>
          <tr><td><strong>Code LOC</strong></td><td>{cm['DOS (Java RMI)']['code_lines']} ({cm['DOS (Java RMI)']['files']} files)</td><td>{cm['DFS (TCP Sockets)']['code_lines']} ({cm['DFS (TCP Sockets)']['files']} files)</td><td>{cm['DWBS (FastAPI REST)']['code_lines']} ({cm['DWBS (FastAPI REST)']['files']} files)</td></tr>
          <tr><td><strong>Overhead</strong></td><td>Low binary JRMP</td><td>Minimal 4B + raw</td><td>HTTP headers + JSON</td></tr>
          <tr><td><strong>Scalability</strong></td><td>Moderate (stateful)</td><td>High I/O per node</td><td>Highest (stateless)</td></tr>
          <tr><td><strong>Interoperability</strong></td><td>JVM-only</td><td>Cross-lang custom</td><td>Universal HTTP/JSON</td></tr>
        </tbody>
      </table>
    </div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr purple"><h2>Fault Tolerance &amp; Technical Challenges</h2><span class="tag">RESILIENCE | 12/13</span></div>
  <div class="body"><div class="grid2" style="grid-template-columns:1.35fr 1fr;">
    <div><img class="shot" src="{uri('terminal_fault_demo.png')}"></div>
    <div class="card purple"><h3>Challenges &amp; Solutions</h3><ul>
      <li><strong>RMI Stub Staleness:</strong> Server stops raise <code>ConnectException</code> (~{bench['dos']['server_stopped_detection_ms']:.0f} ms); clients catch and instruct re-lookup.</li>
      <li><strong>TCP Framing Boundaries:</strong> Fixed stream coalescing with 4B length prefix + atomic <code>.uploading</code> swap.</li>
      <li><strong>Stateless Validation:</strong> Enforced Pydantic schemas &amp; synchronized conflict detection without sessions.</li>
    </ul></div>
  </div></div>
</div>

<div class="slide">
  <div class="hdr teal"><h2>Team Contributions, Video Demo &amp; Conclusion</h2><span class="tag">CONCLUSION | 13/13</span></div>
  <div class="body">
    <table>
      <thead><tr><th>Member &amp; Matric</th><th>Role</th><th>Owned Modules</th><th style="text-align:center;">Share</th></tr></thead>
      <tbody>{contrib_rows}</tbody>
    </table>
    <div class="card teal" style="margin-top:0.25in;">
      <h3>Conclusion &amp; Mandatory Video Demonstration</h3>
      <ul style="font-size:13.5pt;">
        <li>All 3 DCRMS subsystems operate independently, handle errors cleanly, and pass automated integration tests.</li>
        <li><strong>Best-Fit Architecture:</strong> RMI for low-latency typed RPC, TCP sockets for bulk binary files, and REST for scalable open APIs.</li>
        <li><strong>YouTube (Unlisted) Video Link:</strong> <a href="{yt_url}">{yt_url}</a></li>
      </ul>
    </div>
  </div>
</div>

</body>
</html>"""

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    html_path = BUILD_DIR / "slides.html"
    html_path.write_text(html_doc, encoding="utf-8")

    browser = find_browser()
    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}",
        html_path.resolve().as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"Slide PDF generation failed: {proc.stderr}")

    pages = len(re.findall(rb"/Type\s*/Page\b", OUT_PDF.read_bytes()))
    print(f"Generated PDF Slides: {OUT_PPTX.parent / OUT_PDF.name} ({pages} slides)")


def main() -> None:
    cfg = json.loads((HERE / "config_group.json").read_text(encoding="utf-8"))
    bench = json.loads((RESULTS_DIR / "benchmark_results.json").read_text(encoding="utf-8"))
    build_pptx(cfg, bench)
    build_slides_pdf(cfg, bench)


if __name__ == "__main__":
    main()
