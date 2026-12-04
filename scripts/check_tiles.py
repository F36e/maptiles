#!/usr/bin/env python3

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TILES = ROOT / "tiles"
MANIFEST = ROOT / "tile-manifest.json"
EXPECTED_ZOOMS = set(range(3, 7))


def main():
    expected = set(json.loads(MANIFEST.read_text(encoding="utf-8"))["tiles"])
    actual = set()
    found_zooms = set()

    for path in TILES.rglob("*"):
        if not path.is_file():
            continue

        relative = path.relative_to(ROOT).as_posix()
        match = re.fullmatch(r"tiles/(\d+)/(\d+)/(\d+)\.webp", relative)
        if match is None:
            print(f"Percorso tile non valido: {relative}", file=sys.stderr)
            return 1

        zoom, _, _ = map(int, match.groups())
        if zoom not in EXPECTED_ZOOMS:
            print(f"Livello zoom fuori intervallo: {relative}", file=sys.stderr)
            return 1
        found_zooms.add(zoom)
        actual.add(relative)

    missing = sorted(expected - actual)
    unexpected = sorted(actual - expected)
    missing_zooms = sorted(EXPECTED_ZOOMS - found_zooms)

    if missing or unexpected or missing_zooms:
        for path in missing:
            print(f"Tile attesa mancante: {path}", file=sys.stderr)
        for path in unexpected:
            print(f"Tile non presente nel manifest: {path}", file=sys.stderr)
        for zoom in missing_zooms:
            print(f"Nessuna tile presente per il livello zoom {zoom}", file=sys.stderr)
        return 1

    counts = {
        zoom: sum(path.startswith(f"tiles/{zoom}/") for path in actual)
        for zoom in sorted(EXPECTED_ZOOMS)
    }
    print(f"Verificate {len(actual)} tile XYZ; conteggio per zoom: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
