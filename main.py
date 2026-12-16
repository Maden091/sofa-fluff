#!/usr/bin/env python3
"""Validate and deliver the bundled 1024x1024 Sofa Fluff Denial PNG."""

from __future__ import annotations

from pathlib import Path
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
VALID_BIT_DEPTHS = {8, 16}
VALID_COLOR_TYPES = {2, 6}  # RGB or RGBA
IMAGE_FILENAME = "sofa-fluff.png"


def validate_png(data: bytes) -> tuple[int, int]:
    """Validate PNG signature, IHDR dimensions/format, chunk CRCs, IDAT, and IEND."""
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        raise ValueError("Invalid PNG signature")

    offset = 8
    total = len(data)
    width = height = 0
    saw_ihdr = False
    saw_idat = False
    saw_iend = False

    while offset < total:
        if offset + 12 > total:
            raise ValueError("Truncated PNG chunk header")
        chunk_len = struct.unpack(">I", data[offset : offset + 4])[0]
        chunk_type = data[offset + 4 : offset + 8]
        data_start = offset + 8
        data_end = data_start + chunk_len
        crc_end = data_end + 4
        if crc_end > total:
            raise ValueError(f"Truncated PNG chunk: {chunk_type!r}")

        chunk_payload = data[data_start:data_end]
        expected_crc = struct.unpack(">I", data[data_end:crc_end])[0]
        actual_crc = zlib.crc32(chunk_type + chunk_payload) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise ValueError(f"CRC mismatch in PNG chunk {chunk_type!r}")

        if not saw_ihdr:
            if chunk_type != b"IHDR" or chunk_len != 13:
                raise ValueError("First PNG chunk must be a 13-byte IHDR")
            width, height, bit_depth, color_type, comp, flt, interlace = struct.unpack(
                ">IIBBBBB", chunk_payload
            )
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                raise ValueError(
                    f"Expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} PNG, got {width}x{height}"
                )
            if bit_depth not in VALID_BIT_DEPTHS or color_type not in VALID_COLOR_TYPES:
                raise ValueError(
                    f"Unexpected PNG format: bit_depth={bit_depth}, color_type={color_type}"
                )
            if comp != 0 or flt != 0 or interlace not in (0, 1):
                raise ValueError("Invalid PNG IHDR compression/filter/interlace flags")
            saw_ihdr = True
        elif chunk_type == b"IDAT" and chunk_len > 0:
            saw_idat = True
        elif chunk_type == b"IEND":
            if chunk_len != 0:
                raise ValueError("Malformed non-empty IEND chunk")
            saw_iend = True
            if crc_end != total:
                raise ValueError("Unexpected trailing bytes after IEND")
            break

        offset = crc_end

    if not (saw_ihdr and saw_idat and saw_iend):
        raise ValueError("Incomplete PNG stream (missing IHDR, IDAT, or IEND)")

    return width, height


def write_best_effort(path: Path, data: bytes) -> bool:
    """Write bytes to path, returning False if the filesystem is read-only."""
    try:
        path.write_bytes(data)
        return True
    except OSError:
        return False


def deliver(
    source_path: Path | None = None,
    output_dir: Path | None = None,
) -> list[Path]:
    """Load, validate, and deliver the bundled PNG when the output directory exists."""
    script_dir = Path(__file__).resolve().parent
    src = source_path if source_path is not None else script_dir / IMAGE_FILENAME
    out = output_dir if output_dir is not None else Path("/output")

    data = src.read_bytes()
    width, height = validate_png(data)

    written: list[Path] = []
    if out.is_dir():
        for name in ("entry.png", IMAGE_FILENAME):
            target = out / name
            if write_best_effort(target, data):
                written.append(target)

    print(
        f"Validated {src.name} ({width}x{height}, {len(data)} bytes); "
        f"delivered {len(written)} file(s)."
    )
    return written


def main() -> int:
    deliver()
    return 0


if __name__ == "__main__":
    sys.exit(main())
