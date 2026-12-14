#!/usr/bin/env python3
"""Copy the wiki's corrected SVG artwork into a small, organized static asset tree.

The source is the generated wiki artwork produced from the extracted SWF library.
The output is what GitHub Pages serves; the Cloudflare wiki only references it by URL.
"""

from __future__ import annotations

import argparse
import json
import math
import re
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


MOTION_FRAMES = {'Armor': [[0, 0, 0, 1],
           [0, 0, 0, 1],
           [0.35, -0.69, 0.04, 0.9993],
           [0.15, -5.84, 0.04, 0.9993],
           [-0.05, -11.04, 0.04, 0.9993],
           [-0.3, -16.29, 0.04, 0.9993],
           [-0.45, -21.44, 0.04, 0.9993],
           [-0.7, -26.69, 0.04, 0.9993],
           [-0.45, -21.44, 0.04, 0.9993],
           [-0.3, -16.29, 0.04, 0.9993],
           [-0.05, -11.04, 0.04, 0.9993],
           [0.15, -5.84, 0.04, 0.9993],
           [0.35, -0.69, 0.04, 0.9993],
           [0, 0, 0, 1]],
 'Gloves': [[0, 0, 0, 1],
            [0, 0, 0, 1],
            [-1.86, -0.64, 0, 1.0037],
            [-1.06, -7.44, 0, 1.0037],
            [-0.26, -14.24, 0, 1.0037],
            [0.54, -21.04, 0, 1.0037],
            [1.34, -27.84, 0, 1.0037],
            [2.14, -34.64, 0, 1.0037],
            [1.34, -27.84, 0, 1.0037],
            [0.54, -21.04, 0, 1.0037],
            [-0.26, -14.24, 0, 1.0037],
            [-1.06, -7.44, 0, 1.0037],
            [-1.86, -0.64, 0, 1.0037],
            [0, 0, 0, 1]],
 'Boots': [[0, 0, 0, 1],
           [0, 0, 0, 1],
           [0, 0, 0, 1],
           [-0.4, -6.8, 0, 1],
           [-0.8, -13.6, 0, 1],
           [-1.2, -20.4, 0, 1],
           [-1.6, -27.2, 0, 1],
           [-2, -34, 0, 1],
           [-1.6, -27.2, 0, 1],
           [-1.2, -20.4, 0, 1],
           [-0.8, -13.6, 0, 1],
           [-0.4, -6.8, 0, 1],
           [0, 0, 0, 1],
           [0, 0, 0, 1]],
 'Hat': [[0, 0, 0, 1],
         [0, -3.85, 0, 1],
         [0, -7.7, 0, 1],
         [0, -11.55, 0, 1],
         [0, -15.45, 0, 1],
         [0, -19.3, 0, 1],
         [0, -23.15, 0, 1],
         [0, -27, 0, 1],
         [0, -23.15, 0, 1],
         [0, -19.3, 0, 1],
         [0, -15.45, 0, 1],
         [0, -11.55, 0, 1],
         [0, -7.7, 0, 1],
         [0, -3.85, 0, 1]],
 'Sword': [[0, 0, 0, 1],
           [0, 0, 0, 1],
           [0, 0, 0, 1],
           [-2.47, -9.79, 5.24, 0.9993],
           [-4.69, -20.01, 10.48, 0.9993],
           [-6.78, -30.32, 15.54, 0.9991],
           [-8.82, -41.08, 20.78, 0.9985],
           [-10.55, -51.96, 26.09, 0.9987],
           [-8.82, -41.08, 20.78, 0.9985],
           [-6.78, -30.32, 15.54, 0.9991],
           [-4.69, -20.01, 10.48, 0.9993],
           [-2.47, -9.79, 5.24, 0.9993],
           [0, 0, 0, 1],
           [0, 0, 0, 1]],
 'Shield': [[0, 0, 0, 1],
            [0, 0, 0, 1],
            [0, 0, 0, 1],
            [0, -6.2, 0, 1],
            [0, -12.4, 0, 1],
            [0, -18.6, 0, 1],
            [0, -24.8, 0, 1],
            [0, -31, 0, 1],
            [0, -24.8, 0, 1],
            [0, -18.6, 0, 1],
            [0, -12.4, 0, 1],
            [0, -6.2, 0, 1],
            [0, 0, 0, 1],
            [0, 0, 0, 1]]}


def motion_matrix(frame: list[float]) -> tuple[float, float, float, float, float, float]:
    x, y, rotation, scale = frame
    angle = math.radians(rotation)
    cos = math.cos(angle) * scale
    sin = math.sin(angle) * scale
    # CSS "translate rotate scale" composes as T*R*S.
    return (cos, sin, -sin, cos, x, y)


def transformed_points(box: tuple[float, float, float, float], matrix: tuple[float, float, float, float, float, float]) -> list[tuple[float, float]]:
    x0, y0, width, height = box
    x1 = x0 + width
    y1 = y0 + height
    return [
        (matrix[0] * x + matrix[2] * y + matrix[4], matrix[1] * x + matrix[3] * y + matrix[5])
        for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))
    ]


def write_animated_gear(output: Path, counts: Counter[str]) -> int:
    """Wrap tooltip-accurate gear drawings in the Paladin SWF's Loot<slot> motion."""
    bytes_written = 0
    slot_types = {
        "armor": "Armor",
        "gloves": "Gloves",
        "boots": "Boots",
        "hat": "Hat",
        "sword": "Sword",
        "shield": "Shield",
    }
    for source in sorted((output / "gear").rglob("*.svg")):
        relative = source.relative_to(output / "gear")
        slot_type = slot_types.get(relative.parts[1])
        if not slot_type:
            continue
        frames = MOTION_FRAMES[slot_type]
        svg = source.read_text()
        if "</defs>" not in svg:
            continue
        before, body = svg.split("</defs>", 1)
        body = body.removesuffix("</svg>")
        duration = len(frames) / 24
        step = 100 / len(frames)
        keys = []
        for index, (x, y, rotation, scale) in enumerate(frames):
            keys.append(
                f"{index * step:.2f}%{{transform:translate({x}px,{y}px) rotate({rotation}deg) scale({scale})}}"
            )
        keys.append("100%{transform:translate(0px,0px) rotate(0deg) scale(1)}")
        css = (
            "<style>@keyframes dbmove{" + "".join(keys) + "}"
            f".dbmove{{transform-origin:0 0;animation:dbmove {duration:.3f}s linear infinite}}"
            "@media (prefers-reduced-motion:reduce){.dbmove{animation:none}}</style>"
        )
        animated = before + "</defs>" + css + '<g class="dbmove">' + body + "</g></svg>"
        match = re.search(r'viewBox="([^"]+)"', animated)
        if match:
            box = tuple(float(value) for value in match.group(1).split())
            points = [point for frame in frames for point in transformed_points(box, motion_matrix(frame))]
            min_x = min(x for x, _ in points)
            max_x = max(x for x, _ in points)
            min_y = min(y for _, y in points)
            max_y = max(y for _, y in points)
            animated = re.sub(
                r'viewBox="[^"]+"',
                f'viewBox="{round(min_x, 2)} {round(min_y, 2)} {round(max_x - min_x, 2)} {round(max_y - min_y, 2)}"',
                animated,
                count=1,
            )
        target = output / "gear-animated" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(animated)
        counts[str(Path("gear-animated") / relative.parent)] += 1
        bytes_written += target.stat().st_size
    return bytes_written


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

    bytes_written += write_animated_gear(output, counts)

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
