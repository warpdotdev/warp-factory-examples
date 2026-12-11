"""Losslessly encode a real factory YAML file in a tiled QR PNG and verify it."""

import argparse
import hashlib
import json
import math
import zlib
from pathlib import Path

import qrcode
import zxingcpp
from PIL import Image

CHUNK = 900


def decode(image):
    results = zxingcpp.read_barcodes(image, formats=zxingcpp.BarcodeFormat.QRCode)
    parts = {}
    identity = None
    total = None
    for result in results:
        magic, digest, count, index, payload = result.bytes.split(b":", 4)
        if magic != b"POTETO1":
            raise ValueError("Unknown QR envelope")
        key = (digest, int(count))
        if identity is not None and key != (identity, total):
            raise ValueError("Mixed-source QR tiles")
        identity, total = key
        index = int(index)
        if total < 1 or total > 256 or index < 0 or index >= total or index in parts:
            raise ValueError("Invalid or duplicate QR tile")
        parts[index] = payload
    if total is None or len(parts) != total:
        raise ValueError("Incomplete QR image")
    compressed = b"".join(parts[index] for index in range(total))
    inflater = zlib.decompressobj()
    source = inflater.decompress(compressed, 10_000_001)
    if len(source) > 10_000_000 or not inflater.eof or inflater.unused_data:
        raise ValueError("Invalid or oversized compressed QR payload")
    if hashlib.sha256(source).hexdigest().encode() != identity:
        raise ValueError("QR source hash mismatch")
    return source


def encode(source, destination):
    if len(source) > 10_000_000:
        raise ValueError("YAML exceeds the QR source limit")
    compressed = zlib.compress(source, 9)
    chunks = [compressed[n : n + CHUNK] for n in range(0, len(compressed), CHUNK)]
    if len(chunks) > 256:
        raise ValueError("YAML exceeds the QR tile budget")
    digest = hashlib.sha256(source).hexdigest()
    tiles = []
    for index, chunk in enumerate(chunks):
        code = qrcode.QRCode(
            error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=4, border=4
        )
        code.add_data(
            f"POTETO1:{digest}:{len(chunks)}:{index}:".encode() + chunk, optimize=0
        )
        code.make(fit=True)
        tiles.append(code.make_image().convert("RGB"))
    size = max(tile.width for tile in tiles)
    columns = math.ceil(math.sqrt(len(tiles)))
    canvas = Image.new(
        "RGB", (columns * size, math.ceil(len(tiles) / columns) * size), "white"
    )
    for index, tile in enumerate(tiles):
        canvas.paste(tile, ((index % columns) * size, (index // columns) * size))
    canvas.save(destination)
    with Image.open(destination) as saved:
        if decode(saved) != source:
            raise ValueError("Saved QR image failed the full-source round trip")
    return {
        "sha256": digest,
        "source_bytes": len(source),
        "tiles": len(tiles),
        "byte_equal": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("png", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(encode(args.source.read_bytes(), args.png), indent=2))
    except (OSError, ValueError, zlib.error) as error:
        parser.exit(1, f"QR migration failed: {error}\n")


if __name__ == "__main__":
    main()
