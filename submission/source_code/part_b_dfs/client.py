"""
DCRMS Part B: Distributed File System Client (TCP Socket).

Provides both a reusable DFSClient API and a command-line interface supporting:
  - list
  - upload <local_path>
  - download <remote_filename> --out <dest_path>
"""

import argparse
import os
import socket
import sys
from typing import Any, Dict, List

from protocol import (
    ProtocolError,
    compute_sha256,
    recv_header,
    recv_stream_to_file,
    send_file_stream,
    send_frame,
)


class DFSClientError(Exception):
    """Structured error carrying error_code for clean caller handling."""

    def __init__(self, error_code: str, message: str) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message


class DFSClient:
    """TCP socket client for the DCRMS Distributed Document Repository."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 9100,
        timeout: float = 10.0,
        bind_host: str | None = None,
    ) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout
        self.bind_host = bind_host

    def _connect(self) -> socket.socket:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            if self.bind_host:
                sock.bind((self.bind_host, 0))
            sock.connect((self.host, self.port))
            return sock
        except (ConnectionRefusedError, TimeoutError, socket.timeout, OSError) as exc:
            raise DFSClientError(
                "SERVER_UNAVAILABLE",
                f"Cannot connect to DFS server at {self.host}:{self.port} ({exc})",
            ) from exc

    def ping(self) -> Dict[str, Any]:
        with self._connect() as sock:
            send_frame(sock, {"action": "PING"})
            resp = recv_header(sock)
            if resp.get("status") != "OK":
                raise DFSClientError(
                    resp.get("error_code", "UNKNOWN_ERROR"),
                    resp.get("message", "Ping failed"),
                )
            return resp

    def list_files(self) -> List[Dict[str, Any]]:
        with self._connect() as sock:
            send_frame(sock, {"action": "LIST"})
            resp = recv_header(sock)
            if resp.get("status") != "OK":
                raise DFSClientError(
                    resp.get("error_code", "UNKNOWN_ERROR"),
                    resp.get("message", "Failed to list files."),
                )
            return resp.get("files", [])

    def upload_file(
        self,
        local_path: str,
        remote_name: str | None = None,
        resource_id: str = "GENERAL",
        uploader: str = "student",
    ) -> Dict[str, Any]:
        if not os.path.isfile(local_path):
            raise DFSClientError(
                "LOCAL_FILE_NOT_FOUND",
                f"Local file does not exist: {local_path}",
            )

        filename = remote_name or os.path.basename(local_path)
        size = os.path.getsize(local_path)
        sha256 = compute_sha256(local_path)

        with self._connect() as sock:
            header = {
                "action": "UPLOAD",
                "filename": filename,
                "size": size,
                "sha256": sha256,
                "resource_id": resource_id,
                "uploader": uploader,
            }
            send_file_stream(sock, header, local_path)
            resp = recv_header(sock)
            if resp.get("status") != "OK":
                raise DFSClientError(
                    resp.get("error_code", "UPLOAD_FAILED"),
                    resp.get("message", "Upload failed."),
                )
            return resp["file"]

    def download_file(self, remote_filename: str, dest_path: str) -> Dict[str, Any]:
        dest_dir = os.path.dirname(os.path.abspath(dest_path))
        os.makedirs(dest_dir, exist_ok=True)

        with self._connect() as sock:
            send_frame(sock, {"action": "DOWNLOAD", "filename": remote_filename})
            resp = recv_header(sock)
            if resp.get("status") != "OK":
                raise DFSClientError(
                    resp.get("error_code", "DOWNLOAD_FAILED"),
                    resp.get("message", "Download failed."),
                )
            size = int(resp["size"])
            expected_sha = resp.get("sha256", "")
            written, actual_sha = recv_stream_to_file(sock, size, dest_path)
            if expected_sha and expected_sha != actual_sha:
                raise DFSClientError(
                    "INTEGRITY_ERROR",
                    f"Downloaded file checksum mismatch (expected {expected_sha}, got {actual_sha}).",
                )
            return {
                "filename": resp["filename"],
                "size": written,
                "sha256": actual_sha,
                "saved_to": os.path.abspath(dest_path),
            }

    def send_raw_request(self, header: Dict[str, Any]) -> Dict[str, Any]:
        """Send an arbitrary request header (used for invalid-request testing)."""
        with self._connect() as sock:
            send_frame(sock, header)
            return recv_header(sock)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DCRMS Part B: Distributed File System CLI Client"
    )
    parser.add_argument("--host", default="127.0.0.1", help="DFS server host/IP")
    parser.add_argument("--port", type=int, default=9100, help="DFS server TCP port")
    parser.add_argument("--bind-host", default=None, help="Optional client local bind IP")

    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List available documents on the DFS server")

    up = sub.add_parser("upload", help="Upload a document to the DFS server")
    up.add_argument("filepath", help="Path to local file to upload")
    up.add_argument("--name", default=None, help="Optional remote filename")
    up.add_argument("--resource", default="GENERAL", help="Associated campus resource ID")
    up.add_argument("--uploader", default="STU-101", help="Uploader ID")

    down = sub.add_parser("download", help="Download a document from the DFS server")
    down.add_argument("filename", help="Remote filename on the DFS server")
    down.add_argument("--out", required=True, help="Local destination path")

    args = parser.parse_args()
    client = DFSClient(host=args.host, port=args.port, bind_host=args.bind_host)

    try:
        if args.command == "list":
            files = client.list_files()
            print(f"[DFS-Client] Repository contains {len(files)} file(s):")
            for item in files:
                print(
                    f"  - {item['filename']} | {item['size']} bytes | "
                    f"Resource: {item['resource_id']} | Uploader: {item['uploader']} | "
                    f"SHA256: {item['sha256'][:12]}..."
                )
        elif args.command == "upload":
            info = client.upload_file(
                args.filepath,
                remote_name=args.name,
                resource_id=args.resource,
                uploader=args.uploader,
            )
            print(
                f"[DFS-Client] Uploaded '{info['filename']}' ({info['size']} bytes, "
                f"SHA256: {info['sha256'][:12]}...)"
            )
        elif args.command == "download":
            info = client.download_file(args.filename, args.out)
            print(
                f"[DFS-Client] Downloaded '{info['filename']}' ({info['size']} bytes) "
                f"-> {info['saved_to']} [SHA256 verified]"
            )
    except (DFSClientError, ProtocolError) as exc:
        code = getattr(exc, "error_code", "PROTOCOL_ERROR")
        print(f"[DFS-Client][ERROR:{code}] {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
