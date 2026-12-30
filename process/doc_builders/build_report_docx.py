"""
Builds a fully editable, publication-grade .docx version of the Technical Report:
  process/editable_report/KK34302_Assignment2_Technical_Report.docx

Reads group metadata from config_group.json and empirical metrics/charts from
../evaluation_and_testing/results/. Also renders a crisp PNG architecture diagram
for Word compatibility so all figures, charts, tables, code blocks, and terminal
screenshots appear cleanly in Microsoft Word / LibreOffice / Google Docs.
"""

import json
from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RESULTS_DIR = HERE.parent / "evaluation_and_testing" / "results"
OUT_DOCX = HERE.parent / "editable_report" / "KK34302_Assignment2_Technical_Report.docx"
ARCH_PNG = RESULTS_DIR / "diagram_architecture.png"


def generate_architecture_png() -> None:
    """Render a crisp 3-paradigm DCRMS architecture diagram PNG for Word."""
    fig, ax = plt.subplots(figsize=(9.5, 3.2), dpi=220)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 36)
    ax.axis("off")

    rows = [
        (
            24.5,
            "DOS Client (Java)",
            "FacilityClient.java (RMI Stub)",
            "JRMP / Java Serialized",
            "DOS Server + RMI Registry",
            "Port 1099 • FacilityServiceImpl",
            "ConcurrentHashMap",
            "Facilities & Reservations",
            "#dbeafe",
            "#2563eb",
            "#1e3a8a",
        ),
        (
            13.5,
            "DFS Clients A & B (Python)",
            "127.0.0.1 & 127.0.0.2 Sockets",
            "TCP Binary Stream",
            "DFS Multi-Threaded Server",
            "Port 9100 • 64 KiB Framing",
            "Repository Disk Store",
            "Files + _metadata.json",
            "#ede9fe",
            "#7c3aed",
            "#5b21b6",
        ),
        (
            2.5,
            "DWBS API Consumer",
            "client.py (HTTP/JSON)",
            "Stateless HTTP/1.1 + JSON",
            "DWBS FastAPI + Uvicorn",
            "Port 8000 • OpenAPI / JSON",
            "Stateless API State",
            "In-Memory Resource Store",
            "#ccfbf1",
            "#0d9488",
            "#0f766e",
        ),
    ]

    for y, c_title, c_sub, proto, s_title, s_sub, st_title, st_sub, c_bg, border_c, s_bg in rows:
        # Client box
        c_box = patches.FancyBboxPatch(
            (2, y), 22.5, 8.2, boxstyle="round,pad=0.4", facecolor=c_bg, edgecolor=border_c, linewidth=1.6
        )
        ax.add_patch(c_box)
        ax.text(13.25, y + 5.3, c_title, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#0f172a")
        ax.text(13.25, y + 2.4, c_sub, ha="center", va="center", fontsize=8, color="#334155")

        # Arrow Client <-> Server
        ax.annotate(
            "",
            xy=(44.5, y + 4.1),
            xytext=(25.3, y + 4.1),
            arrowprops=dict(arrowstyle="<->", color="#334155", lw=1.6),
        )
        ax.text(34.9, y + 6.2, proto, ha="center", va="center", fontsize=7.6, fontweight="bold", color=s_bg)

        # Server box
        s_box = patches.FancyBboxPatch(
            (45, y), 27, 8.2, boxstyle="round,pad=0.4", facecolor=s_bg, edgecolor=s_bg, linewidth=1.4
        )
        ax.add_patch(s_box)
        ax.text(58.5, y + 5.3, s_title, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#ffffff")
        ax.text(58.5, y + 2.4, s_sub, ha="center", va="center", fontsize=8, color="#e2e8f0")

        # Line Server -> Storage
        ax.plot([72.5, 76.5], [y + 4.1, y + 4.1], color="#64748b", lw=1.4)

        # Storage box
        st_box = patches.FancyBboxPatch(
            (77, y), 21, 8.2,
            boxstyle="round,pad=0.4",
            facecolor="#ffffff",
            edgecolor="#94a3b8",
            linestyle="--",
            linewidth=1.3,
        )
        ax.add_patch(st_box)
        ax.text(87.5, y + 5.3, st_title, ha="center", va="center", fontsize=9, fontweight="bold", color="#0f172a")
        ax.text(87.5, y + 2.4, st_sub, ha="center", va="center", fontsize=7.8, color="#475569")

    fig.patch.set_facecolor("#f8fafc")
    plt.tight_layout(pad=0.3)
    plt.savefig(ARCH_PNG, facecolor=fig.get_facecolor())
    plt.close(fig)


def set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_hyperlink(paragraph, url: str, text: str) -> None:
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1D4ED8")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(color)
    rPr.append(u)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def add_heading_bar(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="3" w:color="1D4ED8"/></w:pBdr>'
    )
    pPr.append(pBdr)
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(13.5)
    run.font.color.rgb = RGBColor(15, 23, 42)


def add_subhead(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(30, 64, 175)


def add_callout(doc: Document, label: str, text: str, border_hex="2563EB", bg_hex="EFF6FF") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_bg(cell, bg_hex)
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f'<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r1 = p.add_run(label + " ")
    r1.bold = True
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = RGBColor(15, 23, 42)
    r2 = p.add_run(text)
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = RGBColor(30, 41, 59)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_code_block(doc: Document, code: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_bg(cell, "0F172A")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(code.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(226, 232, 240)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_styled_table(doc: Document, headers: list, rows: list, col_widths=None) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        set_cell_bg(cell, "1E3A8A")
        set_cell_margins(cell, top=75, bottom=75, left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(255, 255, 255)
        if col_widths:
            cell.width = Inches(col_widths[j])

    for i, row in enumerate(rows):
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            set_cell_bg(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.size = Pt(8.8)
            r.font.color.rgb = RGBColor(30, 41, 59)
            if j == 0:
                r.bold = True
            if col_widths:
                cell.width = Inches(col_widths[j])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.3) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(img_path), width=Inches(width_in))

    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(6)
    cr = cp.add_run(caption)
    cr.italic = True
    cr.font.size = Pt(8.5)
    cr.font.color.rgb = RGBColor(71, 85, 105)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("KK34302 Assignment 2 — DCRMS Technical Report   |   Page ")
    r1.font.size = Pt(8)
    r1.font.color.rgb = RGBColor(100, 116, 139)
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld)


def build_docx(cfg: dict, bench: dict) -> None:
    generate_architecture_png()

    dos_ops = bench["dos"]["operations"]
    dfs_tx = bench["dfs"]["transfers"]
    dwbs_ops = bench["dwbs"]["operations"]
    cm = bench["code_metrics"]

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.65)
    sec.bottom_margin = Inches(0.65)
    sec.left_margin = Inches(0.65)
    sec.right_margin = Inches(0.65)
    add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Segoe UI"
    normal.font.size = Pt(9.8)
    normal.font.color.rgb = RGBColor(30, 41, 59)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.18

    # Cover banner box
    cover_tbl = doc.add_table(rows=1, cols=1)
    cover_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cc = cover_tbl.cell(0, 0)
    set_cell_bg(cc, "F8FAFC")
    set_cell_margins(cc, top=160, bottom=160, left=180, right=180)
    tcPr = cc._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="48" w:space="0" w:color="1D4ED8"/>'
            f'<w:left w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f"</w:tcBorders>"
        )
    )
    cp0 = cc.paragraphs[0]
    cp0.paragraph_format.space_after = Pt(4)
    r_badge = cp0.add_run("KK34302 PARALLEL PROGRAMMING AND DISTRIBUTED SYSTEMS • GROUP ASSIGNMENT 2")
    r_badge.bold = True
    r_badge.font.size = Pt(8.8)
    r_badge.font.color.rgb = RGBColor(30, 64, 175)

    cp1 = cc.add_paragraph()
    cp1.paragraph_format.space_after = Pt(4)
    r_title = cp1.add_run("Integrated Distributed Campus Resource Management System (DCRMS)")
    r_title.bold = True
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    cp2 = cc.add_paragraph()
    cp2.paragraph_format.space_after = Pt(8)
    r_sub = cp2.add_run(
        "Design, Implementation, and Empirical Evaluation of Distributed Object (DOS), "
        "Distributed File (DFS), and Distributed Web-based (DWBS) Paradigms"
    )
    r_sub.font.size = Pt(10.2)
    r_sub.font.color.rgb = RGBColor(51, 65, 85)

    cp3 = cc.add_paragraph()
    cp3.paragraph_format.space_after = Pt(3)
    cp3.add_run("Group Number: ").bold = True
    cp3.add_run(f"{cfg['group_no']}     |     ")
    cp3.add_run("Submission Date: ").bold = True
    cp3.add_run(cfg["date"])

    cp4 = cc.add_paragraph()
    cp4.paragraph_format.space_after = Pt(0)
    cp4.add_run("Video Demonstration (YouTube Unlisted): ").bold = True
    add_hyperlink(cp4, cfg["youtube_url"], cfg["youtube_url"])

    # 1. Introduction
    add_heading_bar(doc, "1. Introduction")
    doc.add_paragraph(
        "Modern university campuses rely on shared physical facilities—such as laboratories, lecture halls, "
        "seminar rooms, and high-performance computing clusters—alongside digital resources like safety manuals, "
        "equipment operating procedures, and floor plans. The Distributed Campus Resource Management System (DCRMS) "
        "addresses this domain by providing students and staff with network-accessible services to inspect availability, "
        "submit reservations, exchange documents, and query catalog metadata over standard Web APIs."
    )
    doc.add_paragraph(
        "Rather than forcing all workloads into a single monolithic protocol, this assignment investigates three "
        "distinct distributed systems paradigms applied to the common DCRMS scenario while keeping each subsystem "
        "independently executable and testable:"
    )
    for bold_prefix, desc in [
        ("Part A — Distributed Object System (DOS): ",
         "A Facility Reservation Application built with Java RMI, exposing remote object methods and transferring serialized Java domain objects over JRMP."),
        ("Part B — Distributed File System (DFS): ",
         "A Distributed Document Repository implemented over raw TCP sockets with a custom length-prefixed binary framing protocol, supporting multi-client upload, download, listing, and SHA-256 verification."),
        ("Part C — Distributed Web-based System (DWBS): ",
         "A stateless RESTful HTTP/JSON Campus Resource Information Service built with FastAPI, enforcing standard HTTP semantics and schema validation."),
    ]:
        bp = doc.add_paragraph(style="List Bullet")
        bp.paragraph_format.space_after = Pt(3)
        r = bp.add_run(bold_prefix)
        r.bold = True
        bp.add_run(desc)

    # 2. Overall System Architecture
    add_heading_bar(doc, "2. Overall System Architecture")
    doc.add_paragraph(
        "Each DCRMS subsystem operates as an autonomous client–server application bound to an independent transport "
        "port and protocol stack. This decoupled architecture allows isolated execution, fault injection, and fair "
        "empirical benchmarking across paradigms."
    )
    add_figure(
        doc,
        ARCH_PNG,
        "Figure 1: Overall DCRMS Architecture illustrating three independent distributed paradigms.",
        width_in=6.7,
    )
    add_styled_table(
        doc,
        ["Subsystem", "Paradigm", "Technology Stack", "Default Endpoint", "DCRMS Responsibility"],
        [
            ["Part A (DOS)", "Distributed Object System", "Java 25 RMI (JRMP)", "127.0.0.1:1099", "Remote facility availability & object-based reservations"],
            ["Part B (DFS)", "Distributed File System", "Python 3 TCP Sockets", "0.0.0.0:9100", "Campus document upload, listing, and multi-client download"],
            ["Part C (DWBS)", "Distributed Web System", "Python FastAPI + Uvicorn", "127.0.0.1:8000", "Stateless RESTful resource catalog & JSON reservation API"],
        ],
        col_widths=[1.05, 1.35, 1.45, 1.15, 1.95],
    )

    # 3. Part A DOS
    add_heading_bar(doc, "3. Part A: Distributed Object System (DOS) Implementation")
    add_subhead(doc, "3.1 Design & Technology Justification")
    doc.add_paragraph(
        "Part A was implemented using Java RMI rather than CORBA or gRPC. Java RMI is built natively into the JDK "
        "(java.rmi.*), requires no external IDL compiler, and preserves native Java object semantics. Clients invoke "
        "methods on a local stub that transparently marshals method arguments and return values over Java Remote Method Protocol (JRMP)."
    )
    add_subhead(doc, "3.2 Remote Interface & Serializable Data Transfer Objects")
    doc.add_paragraph(
        "The remote contract dcrms.common.FacilityReservationService extends java.rmi.Remote and declares six remote "
        "methods throwing RemoteException: listFacilities(), checkAvailability(), submitReservation(), getReservations(), "
        "cancelReservation(), and ping(). Five Serializable DTO classes (Facility, AvailabilityResult, ReservationRequest, "
        "ReservationRecord, and ReservationResponse) encapsulate structured campus data across the network boundary."
    )
    add_code_block(
        doc,
        """public interface FacilityReservationService extends Remote {
    String SERVICE_NAME = "DCRMSFacilityService";
    List<Facility> listFacilities() throws RemoteException;
    AvailabilityResult checkAvailability(String facilityId, String date, String timeSlot) throws RemoteException;
    ReservationResponse submitReservation(ReservationRequest request) throws RemoteException;
    List<ReservationRecord> getReservations(String requesterId) throws RemoteException;
    ReservationResponse cancelReservation(String reservationId, String requesterId) throws RemoteException;
}""",
    )
    add_subhead(doc, "3.3 Server Synchronization & Client Error Handling")
    doc.add_paragraph(
        "On the server, FacilityServiceImpl extends UnicastRemoteObject and manages facilities (LAB-101, HALL-201, "
        "SEM-302, EQP-401, STD-105) inside a LinkedHashMap and reservations inside a ConcurrentHashMap. A dedicated "
        "bookingLock prevents race conditions during double-booking checks. FacilityServer creates an embedded RMI "
        "registry on port 1099 via LocateRegistry.createRegistry(port) and binds the service under DCRMSFacilityService."
    )
    doc.add_paragraph(
        "On the client side, FacilityClient supports both an interactive CLI menu and an automated --demo mode. "
        "When the server is unreachable, FacilityClient explicitly catches java.rmi.ConnectException, UnknownHostException, "
        "NotBoundException, and RemoteException, outputting actionable diagnostics rather than crashing with an unhandled stack trace."
    )
    add_figure(
        doc,
        RESULTS_DIR / "terminal_dos_demo.png",
        "Figure 2: Verified Part A (Java RMI) execution showing serialized object exchange, conflict rejection, and invalid facility handling.",
        width_in=6.2,
    )

    # 4. Part B DFS
    add_heading_bar(doc, "4. Part B: Distributed File System (DFS) Implementation")
    add_subhead(doc, "4.1 Custom TCP Framing Protocol")
    doc.add_paragraph(
        "Part B implements a Distributed Document Repository over raw TCP sockets (socket + threading). Unlike HTTP, "
        "raw TCP provides an unstructured byte stream; therefore, protocol.py defines a deterministic message boundary "
        "format consisting of a 4-byte unsigned big-endian integer header length, a UTF-8 JSON control header, and an "
        "optional binary payload streamed in 64 KiB chunks."
    )
    add_callout(
        doc,
        "Wire Frame Format:",
        "[4B uint32 header_len] + [JSON Header: action, filename, size, sha256, resource_id, uploader] + [raw payload bytes]. "
        "Every uploaded and downloaded file is verified end-to-end using SHA-256 checksums.",
    )
    add_subhead(doc, "4.2 Multi-Threaded Server & Security Controls")
    doc.add_paragraph(
        "DocumentRepositoryServer (server.py) binds to 0.0.0.0:9100 by default and spawns a daemon worker thread per "
        "accepted client socket. Concurrent reads and writes to the persistent index (_metadata.json) are serialized "
        "via a threading.Lock, and file writes use atomic temporary files (.uploading + os.replace) so partial uploads "
        "never corrupt stored documents. To mitigate directory traversal attacks, _validate_filename() rejects empty "
        "strings, path separators (/ or \\), parent references (..), and enforces a strict alphanumeric regex."
    )
    add_subhead(doc, "4.3 Multi-Endpoint Operation & Error Handling")
    doc.add_paragraph(
        "In demo.py, Client A binds to local endpoint 127.0.0.1 and uploads lab_safety_guidelines.txt and gpu_cluster_SOP.txt. "
        "Client B connects from a distinct network endpoint (127.0.0.2), executes LIST to discover available repository files, "
        "and executes DOWNLOAD into an isolated workspace, confirming identical SHA-256 digests. The client and server "
        "systematically handle FILE_NOT_FOUND, INVALID_REQUEST (unknown actions or traversal attempts), INTEGRITY_ERROR, "
        "and SERVER_UNAVAILABLE (catching ConnectionRefusedError / TimeoutError)."
    )
    add_figure(
        doc,
        RESULTS_DIR / "terminal_dfs_demo.png",
        "Figure 3: Verified Part B (TCP Sockets) multi-client upload/download with SHA-256 integrity verification and error handling.",
        width_in=6.2,
    )

    # 5. Part C DWBS
    add_heading_bar(doc, "5. Part C: Distributed Web-based System (DWBS) Implementation")
    add_subhead(doc, "5.1 Stateless RESTful Architecture")
    doc.add_paragraph(
        "Part C implements a RESTful Campus Resource Information Service using Python FastAPI and Uvicorn. Every HTTP "
        "exchange adheres strictly to REST statelessness: the server maintains zero client session state, cookies, or tokens. "
        "Each request carries all context required for processing, and an HTTP middleware injects X-Stateless-Mode: true, "
        "a unique per-request UUID X-Request-ID, and Cache-Control: no-store into every response header."
    )
    add_subhead(doc, "5.2 API Endpoints & HTTP Status Semantics")
    add_styled_table(
        doc,
        ["Method & Path", "Purpose", "Success Status", "Error Statuses Handled"],
        [
            ["GET /health", "Service liveness probe", "200 OK", "—"],
            ["GET /resources", "List campus resources (?category=, ?available=)", "200 OK", "422 Unprocessable Entity (bad query type)"],
            ["GET /resources/{id}", "Retrieve metadata & amenities for one resource", "200 OK", "404 Not Found (unknown resource ID)"],
            ["POST /reservations", "Submit stateless JSON reservation request", "201 Created", "400 Bad Request, 404 Not Found, 409 Conflict, 422"],
            ["DELETE /reservations/{id}", "Cancel an existing reservation", "200 OK", "404 Not Found"],
        ],
        col_widths=[1.6, 2.3, 1.0, 2.05],
    )
    doc.add_paragraph(
        "Incoming JSON payloads on POST /reservations are validated declaratively by a Pydantic model (ReservationCreate) "
        "enforcing ISO date format (YYYY-MM-DD) and minimum field lengths before reaching business logic. A dedicated "
        "client.py API consumer built with requests exercises all endpoints, prints formatted JSON responses and stateless "
        "headers, and catches requests.ConnectionError when the web server is offline."
    )
    add_figure(
        doc,
        RESULTS_DIR / "terminal_dwbs_demo.png",
        "Figure 4: Verified Part C (FastAPI REST) JSON exchanges showing 200 OK, 201 Created, 409 Conflict, 404 Not Found, and 422 validation errors.",
        width_in=6.0,
    )

    # 6. Testing and Comparative Evaluation
    add_heading_bar(doc, "6. Testing and Comparative Evaluation (Part D)")
    add_subhead(doc, "6.1 Experimental Methodology & Fair Comparison Caveat")
    doc.add_paragraph(
        "All benchmarks were executed on the same Windows workstation (Java 25 HotSpot VM, Python 3.13.3) against live "
        "server processes over loopback TCP. Each RPC/API operation was warmed up (5 calls) and measured across 100 "
        "invocations, while DFS file transfers were measured across 5 payload sizes (1 KB to 10 MB)."
    )
    add_callout(
        doc,
        "Methodological Note on Operation Differences:",
        "Numerical comparisons must distinguish between lightweight RPC/API metadata calls (sub-kilobyte payloads in DOS "
        "and DWBS) and bulk binary disk-backed file streaming with SHA-256 hashing in DFS. Comparing raw milliseconds across "
        "a 10 MB file upload and a 200-byte JSON GET without payload context would be misleading; hence we evaluate RPC vs. "
        "REST latency separately from DFS payload scaling.",
    )
    add_subhead(doc, "6.2 Empirical Latency & Throughput Results")
    add_styled_table(
        doc,
        ["System & Operation", "Runs", "Avg (ms)", "Min (ms)", "Max (ms)"],
        [
            ["DOS: ping()", "100", f"{dos_ops['ping']['avg_ms']:.3f}", f"{dos_ops['ping']['min_ms']:.3f}", f"{dos_ops['ping']['max_ms']:.3f}"],
            ["DOS: listFacilities()", "100", f"{dos_ops['listFacilities']['avg_ms']:.3f}", f"{dos_ops['listFacilities']['min_ms']:.3f}", f"{dos_ops['listFacilities']['max_ms']:.3f}"],
            ["DOS: checkAvailability()", "100", f"{dos_ops['checkAvailability']['avg_ms']:.3f}", f"{dos_ops['checkAvailability']['min_ms']:.3f}", f"{dos_ops['checkAvailability']['max_ms']:.3f}"],
            ["DWBS: GET /resources", "100", f"{dwbs_ops['GET /resources']['avg_ms']:.3f}", f"{dwbs_ops['GET /resources']['min_ms']:.3f}", f"{dwbs_ops['GET /resources']['max_ms']:.3f}"],
            ["DWBS: GET /resources/LAB-101", "100", f"{dwbs_ops['GET /resources/LAB-101']['avg_ms']:.3f}", f"{dwbs_ops['GET /resources/LAB-101']['min_ms']:.3f}", f"{dwbs_ops['GET /resources/LAB-101']['max_ms']:.3f}"],
            ["DWBS: POST /reservations", "100", f"{dwbs_ops['POST /reservations']['avg_ms']:.3f}", f"{dwbs_ops['POST /reservations']['min_ms']:.3f}", f"{dwbs_ops['POST /reservations']['max_ms']:.3f}"],
        ],
        col_widths=[2.5, 0.75, 1.2, 1.2, 1.3],
    )
    add_styled_table(
        doc,
        ["DFS Payload Size", "Bytes", "Upload Avg (ms)", "Download Avg (ms)", "Upload Rate", "Download Rate"],
        [
            [r["label"], f"{r['bytes']:,}", f"{r['upload_avg_ms']:.2f}", f"{r['download_avg_ms']:.2f}", f"{r['upload_mbps']:.2f} MiB/s", f"{r['download_mbps']:.2f} MiB/s"]
            for r in dfs_tx
        ],
        col_widths=[1.25, 1.15, 1.15, 1.25, 1.05, 1.1],
    )
    add_figure(
        doc,
        RESULTS_DIR / "chart_rpc_vs_rest_latency.png",
        "Figure 5: Empirical round-trip latency comparison between Java RMI (DOS) and FastAPI HTTP/JSON (DWBS) across 100 warm requests.",
        width_in=6.2,
    )
    add_figure(
        doc,
        RESULTS_DIR / "chart_dfs_scaling.png",
        "Figure 6: DFS TCP socket transfer latency and effective throughput scaling from 1 KB to 10 MB.",
        width_in=6.4,
    )
    doc.add_paragraph(
        f"Key Performance Insights: Java RMI achieved ~2.5–3.5× lower per-call latency (0.565–0.603 ms) than FastAPI REST "
        f"(1.456–2.104 ms) because persistent JRMP binary sockets avoid HTTP header parsing, text-based JSON encoding, and "
        f"ASGI middleware dispatch per call. Meanwhile, in DFS, small 1 KB transfers are dominated by per-connection TCP "
        f"handshake and disk metadata flush (~15–19 ms), whereas 10 MB transfers amortize framing overhead and reach "
        f"{dfs_tx[-1]['upload_mbps']:.2f} MiB/s upload and {dfs_tx[-1]['download_mbps']:.2f} MiB/s download."
    )

    add_subhead(doc, "6.3 Programming Complexity & Code Metrics")
    add_styled_table(
        doc,
        ["Paradigm", "Source Files", "Code LOC (Non-Blank/Comment)", "Total Lines"],
        [
            [k, str(v["files"]), str(v["code_lines"]), str(v["total_lines"])]
            for k, v in cm.items()
        ],
        col_widths=[2.1, 1.2, 2.2, 1.45],
    )
    doc.add_paragraph(
        f"DWBS required the least code ({cm['DWBS (FastAPI REST)']['code_lines']} LOC) because FastAPI and Pydantic automate "
        f"HTTP routing, serialization, and input validation. Java RMI required the most files ({cm['DOS (Java RMI)']['files']}) "
        f"due to explicit DTO classes and remote interface boilerplate, while TCP DFS required substantial custom framing "
        f"and integrity code ({cm['DFS (TCP Sockets)']['code_lines']} LOC) despite Python's concise syntax."
    )
    add_figure(
        doc,
        RESULTS_DIR / "chart_loc_complexity.png",
        "Figure 7: Measured codebase size across the three DCRMS paradigms.",
        width_in=5.8,
    )

    add_subhead(doc, "6.4 Fault Tolerance Evaluation (Server-Stopped Behaviour)")
    for bold_p, text_p in [
        ("DOS (Java RMI): ",
         f"Client failed cleanly in {bench['dos']['server_stopped_detection_ms']:.1f} ms with exit code {bench['dos']['server_stopped_exit_code']}, "
         "catching java.rmi.ConnectException. Live RMI stubs become stale across server restarts unless LocateRegistry.getRegistry() is re-invoked."),
        ("DFS (TCP Sockets): ",
         f"Client raised structured DFSClientError(SERVER_UNAVAILABLE) in {bench['dfs']['server_stopped_detection_ms']:.1f} ms "
         "(within configured 2 s socket timeout). Mid-transfer crashes are safely isolated because uploads write to .uploading staging files before atomic os.replace()."),
        ("DWBS (FastAPI REST): ",
         "Consumer caught requests.ConnectionError / ConnectTimeout cleanly. Stateless REST requests allow clients to recover immediately once the server restarts or a load balancer routes to a healthy replica."),
    ]:
        bp = doc.add_paragraph(style="List Bullet")
        bp.paragraph_format.space_after = Pt(3)
        r = bp.add_run(bold_p)
        r.bold = True
        bp.add_run(text_p)

    add_figure(
        doc,
        RESULTS_DIR / "terminal_fault_demo.png",
        "Figure 8: Observed client error outputs when DOS, DFS, and DWBS servers are stopped.",
        width_in=6.2,
    )

    add_subhead(doc, "6.5 Summary Comparison of Distributed Paradigms")
    add_styled_table(
        doc,
        ["Dimension", "Part A: DOS (Java RMI)", "Part B: DFS (TCP Sockets)", "Part C: DWBS (FastAPI REST)"],
        [
            ["Programming Complexity", "High–Moderate (remote interface, Serializable DTOs, registry setup)", "High (manual framing, chunking, concurrency locks, path validation)", "Low (declarative routes, automatic JSON & OpenAPI validation)"],
            ["Communication Overhead", "Low binary JRMP overhead; tight Java coupling", "Minimal (4-byte length prefix + raw bytes); ideal for bulk files", "Higher per-request HTTP headers + UTF-8 JSON text overhead"],
            ["Scalability", "Moderate; stateful registry & JVM thread-per-connection model", "High I/O throughput per node; horizontal scaling needs shared storage", "Highest; stateless HTTP enables trivial horizontal load balancing"],
            ["Fault Tolerance", "Explicit RemoteException; stale stubs require re-lookup", "Atomic temp-file uploads + SHA-256 verification; socket retries", "Standard HTTP status codes + stateless idempotent retries"],
        ],
        col_widths=[1.35, 1.85, 1.9, 1.85],
    )

    # 7. Individual Contributions
    add_heading_bar(doc, "7. Individual Contributions and Reflections (Part E)")
    doc.add_paragraph(
        "Every group member contributed directly to software design, implementation, empirical evaluation, and documentation. "
        "The table below summarizes module ownership, followed by individual technical reflections."
    )
    add_styled_table(
        doc,
        ["#", "Member Name & Matric", "Primary Role", "Implemented Modules", "Share"],
        [
            [str(i), f"{m['name']}\n{m['matric']}", m["role"], m["modules"], m["contribution_pct"]]
            for i, m in enumerate(cfg["members"], 1)
        ],
        col_widths=[0.4, 1.55, 1.55, 2.8, 0.65],
    )

    add_subhead(doc, "Individual Technical Reflections")
    for m in cfg["members"]:
        add_callout(
            doc,
            f"{m['name']} ({m['matric']}) — {m['role']}:",
            f"\n• Technical Challenge: {m['challenge']}\n• Solution Applied: {m['solution']}\n• Lesson Learned: {m['lesson']}",
            border_hex="0D9488",
            bg_hex="F8FAFC",
        )

    # 8. Conclusion & References
    add_heading_bar(doc, "8. Conclusion & References")
    doc.add_paragraph(
        "This project successfully designed, implemented, and empirically evaluated three independently executable DCRMS "
        "applications across DOS (Java RMI), DFS (TCP Sockets), and DWBS (FastAPI REST). Our test results confirm that no "
        "single paradigm dominates every workload: Java RMI offers ultra-low-latency strongly typed RPC (0.565 ms), raw TCP "
        "sockets deliver superior multi-megabyte binary throughput (237.28 MiB/s) with custom integrity safeguards, and "
        "stateless RESTful HTTP/JSON minimizes development complexity (335 LOC) while maximizing cross-platform interoperability "
        "and horizontal scalability."
    )
    p_vid = doc.add_paragraph()
    p_vid.add_run("Mandatory Video Demonstration (2–3 Minutes): ").bold = True
    add_hyperlink(p_vid, cfg["youtube_url"], cfg["youtube_url"])

    add_subhead(doc, "References")
    refs = [
        "Tanenbaum, A. S., & Van Steen, M. (2023). Distributed Systems (4th ed.). Maarten van Steen.",
        "Oracle Corporation. (2025). Java Remote Method Invocation (RMI) Specification (JDK 25 Documentation).",
        "Python Software Foundation. (2025). socket — Low-level networking interface. Python 3.13 Documentation.",
        "Ramírez, S. (2025). FastAPI Framework Documentation. https://fastapi.tiangolo.com/",
        "Fielding, R. T. (2000). Architectural Styles and the Design of Network-based Software Architectures (Doctoral dissertation, UC Irvine).",
    ]
    for idx, ref in enumerate(refs, 1):
        rp = doc.add_paragraph()
        rp.paragraph_format.space_after = Pt(2)
        rp.add_run(f"[{idx}] {ref}").font.size = Pt(9)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"Generated Editable Word Report: {OUT_DOCX}")


def main() -> None:
    cfg = json.loads((HERE / "config_group.json").read_text(encoding="utf-8"))
    bench = json.loads((RESULTS_DIR / "benchmark_results.json").read_text(encoding="utf-8"))
    build_docx(cfg, bench)


if __name__ == "__main__":
    main()
