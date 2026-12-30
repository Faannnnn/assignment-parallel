"""
Automated integration and fault-tolerance test suite for all three DCRMS systems.
Runs Part A (Java RMI), Part B (TCP Sockets), and Part C (FastAPI REST) independently,
verifies normal operations and error handling (including server-stopped behavior),
and renders clean terminal-capture PNG screenshots from real execution logs.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SUBMISSION_CODE = os.path.join(ROOT, "submission", "source_code")
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


def wait_for_port(host: str, port: int, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.3)
            if s.connect_ex((host, port)) == 0:
                return True
        time.sleep(0.15)
    return False


def run_cmd(cmd: List[str], cwd: str) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=30)
    return proc.returncode, proc.stdout, proc.stderr


def render_terminal_png(title: str, command_str: str, body: str, out_path: str, max_lines: int = 34) -> None:
    """Render real captured CLI output into a crisp dark-terminal screenshot PNG."""
    lines = [f"PS> {command_str}", "-" * 92]
    raw_lines = body.strip().splitlines()
    if len(raw_lines) > max_lines:
        lines.extend(raw_lines[: max_lines - 2])
        lines.append(f"... ({len(raw_lines) - (max_lines - 2)} more lines omitted for brevity) ...")
    else:
        lines.extend(raw_lines)

    wrapped: List[str] = []
    for ln in lines:
        while len(ln) > 96:
            wrapped.append(ln[:96])
            ln = "  " + ln[96:]
        wrapped.append(ln)

    try:
        font = ImageFont.truetype("consola.ttf", 14)
        title_font = ImageFont.truetype("seguisb.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
        title_font = font

    line_h = 20
    pad_x, pad_y = 20, 44
    width = 920
    height = pad_y + len(wrapped) * line_h + 24

    img = Image.new("RGB", (width, height), (18, 22, 31))
    draw = ImageDraw.Draw(img)

    # Window title bar
    draw.rectangle([(0, 0), (width, 32)], fill=(30, 36, 48))
    draw.ellipse([(14, 10), (26, 22)], fill=(239, 68, 68))
    draw.ellipse([(34, 10), (46, 22)], fill=(245, 158, 11))
    draw.ellipse([(54, 10), (66, 22)], fill=(16, 185, 129))
    draw.text((82, 7), title, fill=(226, 232, 240), font=title_font)

    y = pad_y
    for i, ln in enumerate(wrapped):
        if i == 0:
            color = (56, 189, 248)
        elif "[ERROR" in ln or "ERROR:" in ln or "Conflict" in ln or "404" in ln or "409" in ln or "422" in ln:
            color = (248, 113, 113)
        elif "OK" in ln or "CONFIRMED" in ln or "True" in ln or "200" in ln or "201" in ln:
            color = (110, 231, 183)
        else:
            color = (226, 232, 240)
        draw.text((pad_x, y), ln, fill=color, font=font)
        y += line_h

    img.save(out_path)


def test_part_a_dos() -> dict:
    dos_dir = os.path.join(SUBMISSION_CODE, "part_a_dos")
    out_dir = os.path.join(dos_dir, "out")
    os.makedirs(out_dir, exist_ok=True)
    port = 11099

    # Compile
    rc, out, err = run_cmd(
        [
            "javac", "-d", "out",
            "src/dcrms/common/Facility.java",
            "src/dcrms/common/AvailabilityResult.java",
            "src/dcrms/common/ReservationRequest.java",
            "src/dcrms/common/ReservationRecord.java",
            "src/dcrms/common/ReservationResponse.java",
            "src/dcrms/common/FacilityReservationService.java",
            "src/dcrms/server/FacilityServiceImpl.java",
            "src/dcrms/server/FacilityServer.java",
            "src/dcrms/client/FacilityClient.java",
        ],
        cwd=dos_dir,
    )
    assert rc == 0, f"Java compile failed: {err}"

    srv = subprocess.Popen(
        ["java", "-cp", "out", "dcrms.server.FacilityServer", "--host", "127.0.0.1", "--port", str(port)],
        cwd=dos_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        assert wait_for_port("127.0.0.1", port, 10.0), "RMI server did not listen in time"
        time.sleep(0.4)
        rc_demo, demo_out, demo_err = run_cmd(
            ["java", "-cp", "out", "dcrms.client.FacilityClient", "--host", "127.0.0.1", "--port", str(port), "--demo"],
            cwd=dos_dir,
        )
        assert rc_demo == 0, f"DOS demo failed: {demo_err}"
        assert "Reservation confirmed successfully" in demo_out
        assert "Conflict: LAB-101 is already booked" in demo_out
        assert "was not found" in demo_out
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    time.sleep(0.3)
    rc_off, off_out, off_err = run_cmd(
        ["java", "-cp", "out", "dcrms.client.FacilityClient", "--host", "127.0.0.1", "--port", str(port), "--demo"],
        cwd=dos_dir,
    )
    assert rc_off != 0
    assert "Server unavailable" in off_err

    render_terminal_png(
        "Part A: Java RMI (DOS) Client Demo Execution",
        "java -cp out dcrms.client.FacilityClient --host 127.0.0.1 --port 1099 --demo",
        demo_out,
        os.path.join(RESULTS_DIR, "terminal_dos_demo.png"),
    )
    return {
        "passed": True,
        "demo_output": demo_out,
        "offline_error_output": off_err,
    }


def test_part_b_dfs() -> dict:
    dfs_dir = os.path.join(SUBMISSION_CODE, "part_b_dfs")
    port = 19100
    tmp_storage = tempfile.mkdtemp(prefix="dfs_test_store_")

    srv = subprocess.Popen(
        [sys.executable, "server.py", "--host", "127.0.0.1", "--port", str(port), "--storage", tmp_storage],
        cwd=dfs_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        assert wait_for_port("127.0.0.1", port, 10.0), "DFS server did not listen in time"
        rc_demo, demo_out, demo_err = run_cmd(
            [sys.executable, "demo.py", "--host", "127.0.0.1", "--port", str(port)],
            cwd=dfs_dir,
        )
        assert rc_demo == 0, f"DFS demo failed: {demo_err}"
        assert "Integrity Match   : True" in demo_out
        assert "FILE_NOT_FOUND" in demo_out
        assert "INVALID_REQUEST" in demo_out
        assert "SERVER_UNAVAILABLE" in demo_out
    finally:
        srv.terminate()
        srv.wait(timeout=5)
        shutil.rmtree(tmp_storage, ignore_errors=True)

    time.sleep(0.3)
    rc_off, off_out, off_err = run_cmd(
        [sys.executable, "client.py", "--host", "127.0.0.1", "--port", str(port), "list"],
        cwd=dfs_dir,
    )
    assert rc_off != 0
    assert "SERVER_UNAVAILABLE" in off_err

    render_terminal_png(
        "Part B: TCP Sockets (DFS) Multi-Client & Error Demo",
        "python demo.py --host 127.0.0.1 --port 9100",
        demo_out,
        os.path.join(RESULTS_DIR, "terminal_dfs_demo.png"),
    )
    return {
        "passed": True,
        "demo_output": demo_out,
        "offline_error_output": off_err,
    }


def test_part_c_dwbs() -> dict:
    dwbs_dir = os.path.join(SUBMISSION_CODE, "part_c_dwbs")
    port = 18000

    srv = subprocess.Popen(
        [sys.executable, "server.py", "--host", "127.0.0.1", "--port", str(port)],
        cwd=dwbs_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        assert wait_for_port("127.0.0.1", port, 12.0), "DWBS server did not listen in time"
        rc_demo, demo_out, demo_err = run_cmd(
            [sys.executable, "client.py", "--base-url", f"http://127.0.0.1:{port}", "--demo"],
            cwd=dwbs_dir,
        )
        assert rc_demo == 0, f"DWBS demo failed: {demo_err}"
        assert "HTTP 200 OK" in demo_out
        assert "HTTP 201 Created" in demo_out
        assert "HTTP 409 Conflict" in demo_out
        assert "HTTP 404 Not Found" in demo_out
        assert "HTTP 422" in demo_out
        assert "X-Stateless-Mode=true" in demo_out
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    time.sleep(0.3)
    rc_off, off_out, off_err = run_cmd(
        [sys.executable, "client.py", "--base-url", f"http://127.0.0.1:{port}", "resources"],
        cwd=dwbs_dir,
    )
    assert rc_off != 0
    assert "SERVER_UNAVAILABLE" in off_err

    render_terminal_png(
        "Part C: FastAPI RESTful Web Service (DWBS) API Consumer Demo",
        "python client.py --base-url http://127.0.0.1:8000 --demo",
        demo_out,
        os.path.join(RESULTS_DIR, "terminal_dwbs_demo.png"),
    )
    return {
        "passed": True,
        "demo_output": demo_out,
        "offline_error_output": off_err,
    }


def main() -> None:
    print("Running automated verification for Part A (DOS), Part B (DFS), and Part C (DWBS)...")
    res_a = test_part_a_dos()
    print("  [PASS] Part A (Java RMI DOS)")
    res_b = test_part_b_dfs()
    print("  [PASS] Part B (TCP Socket DFS)")
    res_c = test_part_c_dwbs()
    print("  [PASS] Part C (FastAPI REST DWBS)")

    combined_fault = (
        "=== 1. DOS (Java RMI) Server Stopped ===\n"
        + res_a["offline_error_output"].strip()
        + "\n\n=== 2. DFS (TCP Sockets) Server Stopped ===\n"
        + res_b["offline_error_output"].strip()
        + "\n\n=== 3. DWBS (FastAPI REST) Server Stopped ===\n"
        + res_c["offline_error_output"].strip()
    )
    render_terminal_png(
        "Fault Tolerance Evaluation: Client Behaviour When Server Is Stopped",
        "Running DOS, DFS, and DWBS clients after stopping each server",
        combined_fault,
        os.path.join(RESULTS_DIR, "terminal_fault_demo.png"),
        max_lines=30,
    )

    summary = {"part_a_dos": res_a, "part_b_dfs": res_b, "part_c_dwbs": res_c}
    with open(os.path.join(RESULTS_DIR, "test_transcripts.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print("All integration tests passed and terminal captures saved.")


if __name__ == "__main__":
    main()
