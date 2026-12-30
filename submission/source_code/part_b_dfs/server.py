"""
DCRMS Part B: Distributed File System (TCP Socket Document Repository Server).

Supports concurrent clients using Python threads over TCP sockets.
Operations:
  - PING     : Connectivity/latency check
  - LIST     : Return available files and metadata
  - UPLOAD   : Receive and persist a document + metadata
  - DOWNLOAD : Stream a requested document to the client
"""

import argparse
import json
import os
import re
import socket
import threading
from datetime import datetime, timezone
from typing import Any, Dict

from protocol import (
    ProtocolError,
    recv_exact,
    recv_header,
    recv_stream_to_file,
    send_file_stream,
    send_frame,
)

SAFE_FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


class DocumentRepositoryServer:
    """Multi-threaded TCP server managing campus resource documents."""

    def __init__(self, host: str, port: int, storage_dir: str) -> None:
        self.host = host
        self.port = port
        self.storage_dir = os.path.abspath(storage_dir)
        self.index_path = os.path.join(self.storage_dir, "_metadata.json")
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._server_sock: socket.socket | None = None

        os.makedirs(self.storage_dir, exist_ok=True)
        self._metadata: Dict[str, Dict[str, Any]] = self._load_metadata()

    def _load_metadata(self) -> Dict[str, Dict[str, Any]]:
        if os.path.exists(self.index_path):
            try:
                with open(self.index_path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if isinstance(data, dict):
                    return data
            except (OSError, json.JSONDecodeError):
                pass
        return {}

    def _save_metadata(self) -> None:
        tmp_path = self.index_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as fh:
            json.dump(self._metadata, fh, indent=2)
        os.replace(tmp_path, self.index_path)

    @staticmethod
    def _validate_filename(filename: Any) -> str | None:
        if not isinstance(filename, str):
            return None
        name = filename.strip()
        # Block path traversal, separators, and reserved metadata file name
        if (
            not name
            or name == "_metadata.json"
            or "/" in name
            or "\\" in name
            or ".." in name
            or not SAFE_FILENAME_RE.match(name)
        ):
            return None
        return name

    def _log(self, msg: str) -> None:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        print(f"[DFS-Server][{ts}] {msg}", flush=True)

    def start(self) -> None:
        self._server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server_sock.bind((self.host, self.port))
        self._server_sock.listen(64)
        self._server_sock.settimeout(1.0)

        print("=" * 60)
        print(" DCRMS Part B: Distributed File System (TCP Socket Server)")
        print("=" * 60)
        print(f" Listening Endpoint : {self.host}:{self.port}")
        print(f" Storage Directory  : {self.storage_dir}")
        print(" Status             : READY (Press Ctrl+C to stop)")
        print("=" * 60, flush=True)

        try:
            while not self._stop_event.is_set():
                try:
                    client_sock, client_addr = self._server_sock.accept()
                except socket.timeout:
                    continue
                thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_sock, client_addr),
                    daemon=True,
                )
                thread.start()
        except KeyboardInterrupt:
            self._log("Shutdown signal received.")
        finally:
            self.stop()

    def stop(self) -> None:
        self._stop_event.set()
        if self._server_sock is not None:
            try:
                self._server_sock.close()
            except OSError:
                pass

    def _handle_client(self, sock: socket.socket, addr: tuple[str, int]) -> None:
        endpoint = f"{addr[0]}:{addr[1]}"
        try:
            sock.settimeout(30.0)
            header = recv_header(sock)
            action = str(header.get("action", "")).upper().strip()

            if action == "PING":
                send_frame(sock, {"status": "OK", "message": "DCRMS-DFS-OK"})
                return

            if action == "LIST":
                self._handle_list(sock, endpoint)
            elif action == "UPLOAD":
                self._handle_upload(sock, header, endpoint)
            elif action == "DOWNLOAD":
                self._handle_download(sock, header, endpoint)
            else:
                self._log(f"{endpoint} -> INVALID_REQUEST (unknown action='{action}')")
                send_frame(
                    sock,
                    {
                        "status": "ERROR",
                        "error_code": "INVALID_REQUEST",
                        "message": f"Unsupported action '{action}'. Expected LIST, UPLOAD, DOWNLOAD, or PING.",
                    },
                )
        except ProtocolError as exc:
            self._log(f"{endpoint} -> PROTOCOL_ERROR: {exc}")
            try:
                send_frame(
                    sock,
                    {
                        "status": "ERROR",
                        "error_code": "INVALID_REQUEST",
                        "message": f"Malformed protocol frame: {exc}",
                    },
                )
            except OSError:
                pass
        except OSError as exc:
            self._log(f"{endpoint} -> Socket error: {exc}")
        finally:
            try:
                sock.close()
            except OSError:
                pass

    def _handle_list(self, sock: socket.socket, endpoint: str) -> None:
        with self._lock:
            files = sorted(self._metadata.values(), key=lambda x: x["filename"])
        self._log(f"{endpoint} -> LIST ({len(files)} file(s))")
        send_frame(
            sock,
            {
                "status": "OK",
                "count": len(files),
                "files": files,
            },
        )

    def _handle_upload(
        self, sock: socket.socket, header: Dict[str, Any], endpoint: str
    ) -> None:
        filename = self._validate_filename(header.get("filename"))
        size = header.get("size")

        if filename is None:
            send_frame(
                sock,
                {
                    "status": "ERROR",
                    "error_code": "INVALID_REQUEST",
                    "message": "Invalid filename. Use alphanumeric, '.', '_', '-' without path separators.",
                },
            )
            return

        if not isinstance(size, int) or size < 0 or size > 100 * 1024 * 1024:
            send_frame(
                sock,
                {
                    "status": "ERROR",
                    "error_code": "INVALID_REQUEST",
                    "message": "Invalid file size (must be integer between 0 and 100 MiB).",
                },
            )
            return

        resource_id = str(header.get("resource_id", "GENERAL")).strip() or "GENERAL"
        uploader = str(header.get("uploader", "anonymous")).strip() or "anonymous"
        declared_sha256 = str(header.get("sha256", "")).strip().lower()

        target_path = os.path.join(self.storage_dir, filename)
        temp_path = target_path + ".uploading"

        written, actual_sha256 = recv_stream_to_file(sock, size, temp_path)

        if declared_sha256 and declared_sha256 != actual_sha256:
            os.remove(temp_path)
            send_frame(
                sock,
                {
                    "status": "ERROR",
                    "error_code": "INTEGRITY_ERROR",
                    "message": "SHA-256 checksum mismatch after upload.",
                },
            )
            return

        with self._lock:
            os.replace(temp_path, target_path)
            record = {
                "filename": filename,
                "size": written,
                "sha256": actual_sha256,
                "resource_id": resource_id,
                "uploader": uploader,
                "uploaded_from": endpoint,
                "uploaded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            self._metadata[filename] = record
            self._save_metadata()

        self._log(
            f"{endpoint} -> UPLOAD '{filename}' ({written} bytes, resource={resource_id}, uploader={uploader})"
        )
        send_frame(
            sock,
            {
                "status": "OK",
                "message": f"File '{filename}' uploaded successfully.",
                "file": record,
            },
        )

    def _handle_download(
        self, sock: socket.socket, header: Dict[str, Any], endpoint: str
    ) -> None:
        filename = self._validate_filename(header.get("filename"))
        if filename is None:
            send_frame(
                sock,
                {
                    "status": "ERROR",
                    "error_code": "INVALID_REQUEST",
                    "message": "Invalid filename requested.",
                },
            )
            return

        file_path = os.path.join(self.storage_dir, filename)
        with self._lock:
            record = self._metadata.get(filename)

        if not os.path.isfile(file_path) or record is None:
            self._log(f"{endpoint} -> FILE_NOT_FOUND ('{filename}')")
            send_frame(
                sock,
                {
                    "status": "ERROR",
                    "error_code": "FILE_NOT_FOUND",
                    "message": f"Document '{filename}' does not exist in the repository.",
                },
            )
            return

        file_size = os.path.getsize(file_path)
        self._log(f"{endpoint} -> DOWNLOAD '{filename}' ({file_size} bytes)")
        send_file_stream(
            sock,
            {
                "status": "OK",
                "filename": filename,
                "size": file_size,
                "sha256": record["sha256"],
                "resource_id": record.get("resource_id", "GENERAL"),
                "uploader": record.get("uploader", "unknown"),
            },
            file_path,
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DCRMS Part B: Distributed Document Repository TCP Server"
    )
    parser.add_argument("--host", default="0.0.0.0", help="Bind IP/hostname (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=9100, help="TCP port (default: 9100)")
    parser.add_argument(
        "--storage",
        default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "server_storage"),
        help="Directory for stored repository files",
    )
    args = parser.parse_args()

    server = DocumentRepositoryServer(args.host, args.port, args.storage)
    server.start()


if __name__ == "__main__":
    main()
