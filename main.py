#!/usr/bin/env python3
"""Entrypoint for Sofa Fluff Denial v3.

Validates the bundled square PNG artwork (sofa-fluff.png) using the Python
standard library only, then exports entry.png and sofa-fluff.png to
MAKEFUN_OUTPUT_DIR and/or /output when available. Exits 0 gracefully on
read-only filesystems and works regardless of current working directory.
"""

from __future__ import annotations

import os
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB
IMAGE_FILENAME = "sofa-fluff.png"


def validate_png(data: bytes) -> tuple[int, int]:
    """Validate PNG signature and square IHDR metadata, returning (width, height)."""
    if len(data) < 33:
        raise ValueError(f"PNG file too short: {len(data)} bytes")
    if len(data) > MAX_BYTES:
        raise ValueError(f"PNG exceeds 1 MiB limit: {len(data)} bytes")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("Invalid PNG signature")

    ihdr_len = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR" or ihdr_len != 13:
        raise ValueError(f"Invalid IHDR chunk: type={chunk_type!r}, len={ihdr_len}")

    width, height = struct.unpack(">II", data[16:24])
    if width != height:
        raise ValueError(f"Image must be square, got {width}x{height}")
    if width != EXPECTED_SIZE:
        raise ValueError(f"Expected {EXPECTED_SIZE}x{EXPECTED_SIZE}, got {width}x{height}")

    # Verify full PNG chunk stream: bounds, CRC32, at least one IDAT, and final IEND.
    offset = 8
    has_idat = False
    saw_iend = False
    total = len(data)
    while offset < total:
        if offset + 12 > total:
            raise ValueError(f"Truncated PNG chunk header at offset {offset}")
        length = struct.unpack(">I", data[offset : offset + 4])[0]
        ctype = data[offset + 4 : offset + 8]
        chunk_end = offset + 8 + length
        crc_end = chunk_end + 4
        if crc_end > total:
            raise ValueError(f"Truncated PNG chunk {ctype!r} at offset {offset}")

        expected_crc = struct.unpack(">I", data[chunk_end:crc_end])[0]
        actual_crc = zlib.crc32(data[offset + 4 : chunk_end]) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise ValueError(
                f"CRC mismatch in {ctype!r} chunk: expected {expected_crc:#010x}, got {actual_crc:#010x}"
            )

        if ctype == b"IDAT":
            has_idat = True
        offset = crc_end
        if ctype == b"IEND":
            saw_iend = True
            break

    if not has_idat:
        raise ValueError("PNG is missing IDAT image data")
    if not saw_iend:
        raise ValueError("PNG is missing IEND terminator")

    return width, height


def resolve_output_dirs() -> list[Path]:
    """Collect distinct target output directories from env and /output."""
    dirs: list[Path] = []
    seen: set[str] = set()

    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        candidate = Path(env_dir)
        key = os.path.normpath(str(candidate))
        seen.add(key)
        dirs.append(candidate)

    default_output = Path("/output")
    if default_output.is_dir():
        key = os.path.normpath(str(default_output))
        if key not in seen:
            dirs.append(default_output)

    return dirs


def write_outputs(data: bytes, output_dirs: list[Path], source_path: Path) -> list[Path]:
    """Write entry.png and sofa-fluff.png into each output directory safely."""
    written: list[Path] = []
    resolved_source = source_path.resolve()
    for out_dir in output_dirs:
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            for name in ("entry.png", IMAGE_FILENAME):
                dest = out_dir / name
                if dest.resolve() == resolved_source:
                    continue
                dest.write_bytes(data)
                written.append(dest)
        except OSError as exc:
            print(f"Notice: skipped writing to {out_dir} ({exc})", file=sys.stderr)
    return written


def main() -> int:
    image_path = Path(__file__).resolve().parent / IMAGE_FILENAME
    try:
        data = image_path.read_bytes()
    except OSError as exc:
        print(f"Error: unable to read {image_path}: {exc}", file=sys.stderr)
        return 1

    try:
        width, height = validate_png(data)
    except ValueError as exc:
        print(f"Error: invalid artwork {image_path}: {exc}", file=sys.stderr)
        return 1

    written = write_outputs(data, resolve_output_dirs(), image_path)
    print(f"OK: {IMAGE_FILENAME} verified ({width}x{height} PNG, {len(data)} bytes)")
    for path in written:
        print(f"Wrote: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
