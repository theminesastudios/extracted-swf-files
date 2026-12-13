#!/usr/bin/env python3
"""Copy the wiki's corrected SVG artwork into a small, organized static asset tree.

The source is the generated wiki artwork produced from the extracted SWF library.
The output is what GitHub Pages serves; the Cloudflare wiki only references it by URL.
"""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter
from pathlib import Path


def icon_category(name: str) -> str:
    if name.startswith("a_PowerIcon"):
        return "powers"
    if name.startswith("a_Signet"):
        return "talents"
    if name.startswith("a_RuneIcon"):
        return "runes"
    if name.startswith("a_CharmIcon"):
        return "charms"
    if name.startswith("a_MaterialIcon"):
        return "materials"
    if name.startswith("a_EggArt"):
        return "eggs"
    if name.startswith("a_Dye") or name.startswith("DyeWindow"):
        return "dyes"
    if name.startswith("Portrait-"):
        return "portraits"
    if name.startswith("_IconArt"):
        return "classes"
    if name.startswith("_Doodad"):
        return "doodads"
    if name.startswith("a_StoreIcon"):
        return "store"
    return "misc"


def asset_relative_path(directory: str, filename: str) -> Path:
    stem = Path(filename).stem
    if directory == "art":
        parts = stem.split("-")
        class_name = parts[0].lower() if len(parts) > 1 else "shared"
        slot = parts[1].lower() if len(parts) > 2 else "misc"
        return Path("gear") / class_name / slot / filename
    if directory == "creatures":
        family = stem.split("-", 1)[0].lower() or "misc"
        return Path("creatures") / family / filename
    if directory == "icons":
        return Path("icons") / icon_category(stem) / filename
    if directory == "maps":
        return Path("maps") / filename
    return Path(directory) / filename


def extract(source: Path, output: Path) -> None:
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)

    counts: Counter[str] = Counter()
    bytes_written = 0
    for directory in ("icons", "art", "creatures", "maps"):
        source_dir = source / directory
        if not source_dir.is_dir():
            raise SystemExit(f"missing source directory: {source_dir}")
        for file in sorted(source_dir.glob("*.svg")):
            relative = asset_relative_path(directory, file.name)
            target = output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, target)
            counts[str(relative.parent)] += 1
            bytes_written += file.stat().st_size

    manifest = {
        "source": "Corrected SVG artwork generated from the extracted Dungeon Blitz SWF library",
        "files": sum(counts.values()),
        "bytes": bytes_written,
        "groups": dict(sorted(counts.items())),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"extracted {manifest['files']} SVGs ({bytes_written / 1024 / 1024:.1f} MiB) to {output}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True, help="wiki directory containing icons/, art/, creatures/ and maps/")
    parser.add_argument("--output", type=Path, required=True, help="asset output directory")
    args = parser.parse_args()
    extract(args.source, args.output)


if __name__ == "__main__":
    main()
