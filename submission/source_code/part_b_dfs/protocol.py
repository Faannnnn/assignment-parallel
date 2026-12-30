"""
Shared binary-framed TCP protocol utilities for DCRMS Part B (Distributed File System).

Wire format for every message:
  [4-byte unsigned big-endian int: header_length]
  [header_length bytes: UTF-8 encoded JSON metadata object]
  [payload_size bytes (optional, indicated by header["size"]): raw file bytes]
"""

import hashlib
import json
import socket
import struct
from typing import Any, Dict, Optional, Tuple

HEADER_STRUCT = struct.Struct("!I")
MAX_HEADER_BYTES = 1024 * 1024  # 1 MiB safety cap for JSON header
CHUNK_SIZE = 65536  # 64 KiB streaming chunks


class ProtocolError(Exception):
    """Raised when a malformed or truncated protocol frame is encountered."""


def recv_exact(sock: socket.socket, num_bytes: int) -> bytes:
    """Receive an exact number of bytes from a TCP stream or raise ProtocolError."""
    chunks = []
    remaining = num_bytes
    while remaining > 0:
        chunk = sock.recv(remaining)
        if not chunk:
            raise ProtocolError(
                f"Connection closed unexpectedly with {remaining} byte(s) remaining."
            )
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def send_frame(
    sock: socket.socket,
    header: Dict[str, Any],
    payload: Optional[bytes] = None,
) -> None:
    """Send a length-prefixed JSON header and optional in-memory binary payload."""
    header_bytes = json.dumps(header, ensure_ascii=False).encode("utf-8")
    if len(header_bytes) > MAX_HEADER_BYTES:
        raise ProtocolError("Header exceeds maximum allowed length.")
    sock.sendall(HEADER_STRUCT.pack(len(header_bytes)))
    sock.sendall(header_bytes)
    if payload:
        sock.sendall(payload)


def send_file_stream(
    sock: socket.socket,
    header: Dict[str, Any],
    file_path: str,
) -> str:
    """Send a JSON header followed by a file streamed in 64 KiB chunks; return SHA-256."""
    header_bytes = json.dumps(header, ensure_ascii=False).encode("utf-8")
    sock.sendall(HEADER_STRUCT.pack(len(header_bytes)))
    sock.sendall(header_bytes)

    digest = hashlib.sha256()
    with open(file_path, "rb") as fh:
        while True:
            chunk = fh.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
            sock.sendall(chunk)
    return digest.hexdigest()


def recv_header(sock: socket.socket) -> Dict[str, Any]:
    """Read and parse the length-prefixed JSON header from a TCP socket."""
    raw_len = recv_exact(sock, HEADER_STRUCT.size)
    (header_len,) = HEADER_STRUCT.unpack(raw_len)
    if header_len == 0 or header_len > MAX_HEADER_BYTES:
        raise ProtocolError(f"Invalid header length: {header_len}")
    raw_header = recv_exact(sock, header_len)
    try:
        header = json.loads(raw_header.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProtocolError(f"Malformed JSON header: {exc}") from exc
    if not isinstance(header, dict):
        raise ProtocolError("Protocol header must be a JSON object.")
    return header


def recv_stream_to_file(
    sock: socket.socket,
    expected_size: int,
    dest_path: str,
) -> Tuple[int, str]:
    """Stream expected_size bytes from sock into dest_path; return (bytes_written, sha256)."""
    digest = hashlib.sha256()
    remaining = expected_size
    written = 0
    with open(dest_path, "wb") as fh:
        while remaining > 0:
            to_read = min(CHUNK_SIZE, remaining)
            chunk = sock.recv(to_read)
            if not chunk:
                raise ProtocolError(
                    f"Stream truncated during file transfer ({remaining} byte(s) missing)."
                )
            fh.write(chunk)
            digest.update(chunk)
            written += len(chunk)
            remaining -= len(chunk)
    return written, digest.hexdigest()


def compute_sha256(file_path: str) -> str:
    """Compute SHA-256 hex digest for a local file."""
    digest = hashlib.sha256()
    with open(file_path, "rb") as fh:
        while True:
            chunk = fh.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()
