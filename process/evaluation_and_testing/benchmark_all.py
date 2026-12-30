"""
Empirical benchmark & comparative evaluation suite for DCRMS (Part D).

Measures on real running servers:
  1. Part A (DOS - Java RMI): 100 warm remote invocations (ping, listFacilities, checkAvailability)
  2. Part B (DFS - TCP Sockets): Upload & download transfer latency and throughput for
     1 KB, 100 KB, 1 MB, 5 MB, and 10 MB payloads.
  3. Part C (DWBS - FastAPI REST): 100 sequential HTTP/JSON requests across GET /resources,
     GET /resources/LAB-101, and POST /reservations.
  4. Fault tolerance: Client failure detection latency when servers are stopped.
  5. Code complexity: Actual source file counts & non-blank, non-comment LOC across all 3 parts.

Generates:
  - results/benchmark_results.json
  - results/chart_rpc_vs_rest_latency.png
  - results/chart_dfs_scaling.png
  - results/chart_loc_complexity.png
"""

import json
import os
import re
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from typing import Dict, List

import matplotlib.pyplot as plt
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SUBMISSION_CODE = os.path.join(ROOT, "submission", "source_code")
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(SUBMISSION_CODE, "part_b_dfs"))
from client import DFSClient, DFSClientError  # noqa: E402


def wait_for_port(host: str, port: int, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.25)
            if s.connect_ex((host, port)) == 0:
                return True
        time.sleep(0.1)
    return False


def benchmark_dos() -> Dict:
    dos_dir = os.path.join(SUBMISSION_CODE, "part_a_dos")
    port = 11199
    srv = subprocess.Popen(
        ["java", "-cp", "out", "dcrms.server.FacilityServer", "--host", "127.0.0.1", "--port", str(port)],
        cwd=dos_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        assert wait_for_port("127.0.0.1", port, 10.0)
        time.sleep(0.4)
        proc = subprocess.run(
            ["java", "-cp", "out", "dcrms.client.FacilityClient", "--host", "127.0.0.1", "--port", str(port), "--benchmark", "100"],
            cwd=dos_dir,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, proc.stderr
        ops = {}
        for line in proc.stdout.splitlines():
            m = re.match(
                r"BENCHMARK_RESULT op=(\S+) runs=(\d+) avg_ms=([0-9.]+) min_ms=([0-9.]+) max_ms=([0-9.]+)",
                line.strip(),
            )
            if m:
                ops[m.group(1)] = {
                    "runs": int(m.group(2)),
                    "avg_ms": float(m.group(3)),
                    "min_ms": float(m.group(4)),
                    "max_ms": float(m.group(5)),
                }
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    # Fault detection latency when server is stopped
    t0 = time.perf_counter()
    fail_proc = subprocess.run(
        ["java", "-cp", "out", "dcrms.client.FacilityClient", "--host", "127.0.0.1", "--port", str(port), "--demo"],
        cwd=dos_dir,
        capture_output=True,
        text=True,
        timeout=15,
    )
    fail_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "operations": ops,
        "server_stopped_exit_code": fail_proc.returncode,
        "server_stopped_detection_ms": round(fail_ms, 2),
    }


def benchmark_dfs() -> Dict:
    dfs_dir = os.path.join(SUBMISSION_CODE, "part_b_dfs")
    port = 19200
    tmp_store = tempfile.mkdtemp(prefix="dfs_bench_store_")
    tmp_work = tempfile.mkdtemp(prefix="dfs_bench_work_")

    sizes = [
        ("1 KB", 1024, 5),
        ("100 KB", 100 * 1024, 5),
        ("1 MB", 1024 * 1024, 5),
        ("5 MB", 5 * 1024 * 1024, 3),
        ("10 MB", 10 * 1024 * 1024, 3),
    ]

    srv = subprocess.Popen(
        [sys.executable, "server.py", "--host", "127.0.0.1", "--port", str(port), "--storage", tmp_store],
        cwd=dfs_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    results = []
    try:
        assert wait_for_port("127.0.0.1", port, 10.0)
        client = DFSClient("127.0.0.1", port, timeout=30.0)

        # Warmup
        warm_file = os.path.join(tmp_work, "warm.bin")
        with open(warm_file, "wb") as fh:
            fh.write(os.urandom(4096))
        client.upload_file(warm_file, remote_name="warm.bin")
        client.download_file("warm.bin", os.path.join(tmp_work, "warm_dl.bin"))

        for label, num_bytes, reps in sizes:
            src_path = os.path.join(tmp_work, f"payload_{num_bytes}.bin")
            dl_path = os.path.join(tmp_work, f"dl_{num_bytes}.bin")
            with open(src_path, "wb") as fh:
                fh.write(os.urandom(num_bytes))

            up_times = []
            dl_times = []
            for _ in range(reps):
                t0 = time.perf_counter()
                client.upload_file(src_path, remote_name=f"bench_{num_bytes}.bin")
                up_times.append((time.perf_counter() - t0) * 1000.0)

                t1 = time.perf_counter()
                client.download_file(f"bench_{num_bytes}.bin", dl_path)
                dl_times.append((time.perf_counter() - t1) * 1000.0)

            avg_up = statistics.mean(up_times)
            avg_dl = statistics.mean(dl_times)
            mb = num_bytes / (1024 * 1024)
            results.append({
                "label": label,
                "bytes": num_bytes,
                "reps": reps,
                "upload_avg_ms": round(avg_up, 3),
                "download_avg_ms": round(avg_dl, 3),
                "upload_mbps": round(mb / (avg_up / 1000.0), 2),
                "download_mbps": round(mb / (avg_dl / 1000.0), 2),
            })
    finally:
        srv.terminate()
        srv.wait(timeout=5)
        shutil.rmtree(tmp_store, ignore_errors=True)
        shutil.rmtree(tmp_work, ignore_errors=True)

    # Fault detection latency when server is stopped
    t0 = time.perf_counter()
    try:
        DFSClient("127.0.0.1", port, timeout=2.0).list_files()
        err_code = "NONE"
    except DFSClientError as exc:
        err_code = exc.error_code
    fail_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "transfers": results,
        "server_stopped_error_code": err_code,
        "server_stopped_detection_ms": round(fail_ms, 2),
    }


def benchmark_dwbs() -> Dict:
    dwbs_dir = os.path.join(SUBMISSION_CODE, "part_c_dwbs")
    port = 18100
    srv = subprocess.Popen(
        [sys.executable, "server.py", "--host", "127.0.0.1", "--port", str(port)],
        cwd=dwbs_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        assert wait_for_port("127.0.0.1", port, 12.0)
        session = requests.Session()
        # Warmup
        for _ in range(5):
            session.get(f"{base}/resources", timeout=5)

        def measure(fn, runs=100):
            lat = []
            for idx in range(runs):
                t0 = time.perf_counter()
                fn(idx)
                lat.append((time.perf_counter() - t0) * 1000.0)
            lat_sorted = sorted(lat)
            p95 = lat_sorted[int(0.95 * len(lat_sorted)) - 1]
            return {
                "runs": runs,
                "avg_ms": round(statistics.mean(lat), 4),
                "min_ms": round(min(lat), 4),
                "max_ms": round(max(lat), 4),
                "p95_ms": round(p95, 4),
            }

        get_all = measure(lambda i: session.get(f"{base}/resources", timeout=5))
        get_one = measure(lambda i: session.get(f"{base}/resources/LAB-101", timeout=5))
        post_res = measure(
            lambda i: session.post(
                f"{base}/reservations",
                json={
                    "resource_id": "SEM-302",
                    "requester_id": f"BENCH-{i}",
                    "requester_name": "Benchmark Runner",
                    "date": "2027-01-15",
                    "time_slot": f"SLOT-{i:03d}",
                    "purpose": "HTTP/JSON POST latency benchmark",
                },
                timeout=5,
            )
        )
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    t0 = time.perf_counter()
    try:
        requests.get(f"{base}/resources", timeout=2)
        err_name = "NONE"
    except requests.ConnectionError as exc:
        err_name = type(exc).__name__
    fail_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "operations": {
            "GET /resources": get_all,
            "GET /resources/LAB-101": get_one,
            "POST /reservations": post_res,
        },
        "server_stopped_exception": err_name,
        "server_stopped_detection_ms": round(fail_ms, 2),
    }


def count_code_metrics() -> Dict:
    def scan(folder: str, exts: tuple) -> Dict:
        files = 0
        total_lines = 0
        code_lines = 0
        for root, _, names in os.walk(folder):
            for name in names:
                if name.endswith(exts):
                    files += 1
                    with open(os.path.join(root, name), "r", encoding="utf-8") as fh:
                        for ln in fh:
                            total_lines += 1
                            s = ln.strip()
                            if s and not s.startswith(("#", "//", "/*", "*")):
                                code_lines += 1
        return {"files": files, "total_lines": total_lines, "code_lines": code_lines}

    return {
        "DOS (Java RMI)": scan(os.path.join(SUBMISSION_CODE, "part_a_dos", "src"), (".java",)),
        "DFS (TCP Sockets)": scan(os.path.join(SUBMISSION_CODE, "part_b_dfs"), (".py",)),
        "DWBS (FastAPI REST)": scan(os.path.join(SUBMISSION_CODE, "part_c_dwbs"), (".py",)),
    }


def generate_charts(data: Dict) -> None:
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cbd5e1", "axes.linewidth": 0.8})

    # 1. RPC (Java RMI) vs REST (FastAPI) Latency
    dos_ops = data["dos"]["operations"]
    dwbs_ops = data["dwbs"]["operations"]
    labels = [
        "RMI: ping()",
        "RMI: listFacilities()",
        "RMI: checkAvailability()",
        "REST: GET /resources",
        "REST: GET /resources/{id}",
        "REST: POST /reservations",
    ]
    avgs = [
        dos_ops["ping"]["avg_ms"],
        dos_ops["listFacilities"]["avg_ms"],
        dos_ops["checkAvailability"]["avg_ms"],
        dwbs_ops["GET /resources"]["avg_ms"],
        dwbs_ops["GET /resources/LAB-101"]["avg_ms"],
        dwbs_ops["POST /reservations"]["avg_ms"],
    ]
    colors = ["#2563eb", "#2563eb", "#2563eb", "#0d9488", "#0d9488", "#0d9488"]

    fig, ax = plt.subplots(figsize=(8.2, 4.0), dpi=180)
    bars = ax.barh(labels[::-1], avgs[::-1], color=colors[::-1], height=0.58)
    ax.set_xlabel("Average Round-Trip Latency (ms) across 100 Warm Requests")
    ax.set_title("DOS (Java RMI) vs. DWBS (FastAPI REST) Per-Operation Latency", fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    for bar, val in zip(bars, avgs[::-1]):
        ax.text(val + max(avgs) * 0.02, bar.get_y() + bar.get_height() / 2, f"{val:.3f} ms", va="center", fontsize=9)
    ax.set_xlim(0, max(avgs) * 1.22)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "chart_rpc_vs_rest_latency.png"))
    plt.close(fig)

    # 2. DFS TCP Scaling across 1 KB - 10 MB
    transfers = data["dfs"]["transfers"]
    size_labels = [t["label"] for t in transfers]
    up_ms = [t["upload_avg_ms"] for t in transfers]
    dl_ms = [t["download_avg_ms"] for t in transfers]
    up_mbps = [t["upload_mbps"] for t in transfers]
    dl_mbps = [t["download_mbps"] for t in transfers]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.8), dpi=180)
    x = range(len(size_labels))
    w = 0.36
    ax1.bar([i - w / 2 for i in x], up_ms, width=w, label="Upload (ms)", color="#7c3aed")
    ax1.bar([i + w / 2 for i in x], dl_ms, width=w, label="Download (ms)", color="#f59e0b")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(size_labels)
    ax1.set_ylabel("Transfer Time (ms)")
    ax1.set_title("DFS Transfer Latency vs. File Size", fontweight="bold")
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.45)

    ax2.plot(list(x), up_mbps, marker="o", linewidth=2.2, label="Upload (MiB/s)", color="#7c3aed")
    ax2.plot(list(x), dl_mbps, marker="s", linewidth=2.2, label="Download (MiB/s)", color="#f59e0b")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(size_labels)
    ax2.set_ylabel("Effective Throughput (MiB/s)")
    ax2.set_title("DFS Effective Throughput vs. File Size", fontweight="bold")
    ax2.legend()
    ax2.grid(True, linestyle="--", alpha=0.45)

    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "chart_dfs_scaling.png"))
    plt.close(fig)

    # 3. Implementation Complexity (LOC & File Count)
    cm = data["code_metrics"]
    paradigms = list(cm.keys())
    code_loc = [cm[p]["code_lines"] for p in paradigms]
    total_loc = [cm[p]["total_lines"] for p in paradigms]

    fig, ax = plt.subplots(figsize=(7.6, 3.6), dpi=180)
    x = range(len(paradigms))
    w = 0.35
    b1 = ax.bar([i - w / 2 for i in x], code_loc, width=w, label="Non-Blank/Comment LOC", color="#1e40af")
    b2 = ax.bar([i + w / 2 for i in x], total_loc, width=w, label="Total Lines (incl. Docs/Comments)", color="#93c5fd")
    ax.set_xticks(list(x))
    ax.set_xticklabels(paradigms)
    ax.set_ylabel("Lines of Code")
    ax.set_title("Codebase Size & Implementation Complexity Comparison", fontweight="bold")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    for bar in b1:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 8, str(int(bar.get_height())), ha="center", fontsize=9)
    for bar in b2:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 8, str(int(bar.get_height())), ha="center", fontsize=9)
    ax.set_ylim(0, max(total_loc) * 1.18)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "chart_loc_complexity.png"))
    plt.close(fig)


def main() -> None:
    print("Running empirical benchmarks...")
    dos_res = benchmark_dos()
    print("  DOS benchmark done:", dos_res["operations"])
    dfs_res = benchmark_dfs()
    print("  DFS benchmark done:", len(dfs_res["transfers"]), "file sizes measured")
    dwbs_res = benchmark_dwbs()
    print("  DWBS benchmark done:", dwbs_res["operations"])
    code_metrics = count_code_metrics()
    print("  Code metrics:", code_metrics)

    results = {
        "dos": dos_res,
        "dfs": dfs_res,
        "dwbs": dwbs_res,
        "code_metrics": code_metrics,
    }
    with open(os.path.join(RESULTS_DIR, "benchmark_results.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)

    generate_charts(results)
    print("Charts and benchmark_results.json saved successfully.")


if __name__ == "__main__":
    main()
