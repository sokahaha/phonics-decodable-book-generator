#!/usr/bin/env python3
"""Split an exact 2×2 storyboard into four equal 4:3 panels.

When an efficiency-mode book uses these panels in final print output, callers
must visually validate every crop and regenerate any failed page individually.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


def split_storyboard(
    source: Path,
    output_dir: Path,
    prefix: str,
    gutter: int = 0,
    start_index: int = 1,
    count: int = 4,
    aspect_ratio: tuple[int, int] = (4, 3),
) -> list[Path]:
    """Crop validated 2×2 panels with the same ratio as final story art."""
    if gutter < 0:
        raise ValueError("gutter must be zero or positive")
    if start_index < 1:
        raise ValueError("start_index must be at least 1")
    if not 1 <= count <= 4:
        raise ValueError("count must be between 1 and 4")
    with Image.open(source) as image:
        width, height = image.size
        inner_width = width - gutter
        inner_height = height - gutter
        if inner_width <= 0 or inner_height <= 0 or inner_width % 2 or inner_height % 2:
            raise ValueError("image dimensions minus gutter must split evenly into a 2×2 grid")
        panel_width = inner_width // 2
        panel_height = inner_height // 2
        ratio_width, ratio_height = aspect_ratio
        if panel_width * ratio_height != panel_height * ratio_width:
            raise ValueError(
                f"each panel must be {ratio_width}:{ratio_height}; got {panel_width}:{panel_height}"
            )
        output_dir.mkdir(parents=True, exist_ok=True)
        paths: list[Path] = []
        for row in range(2):
            for column in range(2):
                if len(paths) == count:
                    return paths
                left = column * (panel_width + gutter)
                top = row * (panel_height + gutter)
                output = output_dir / f"{prefix}_{start_index + row * 2 + column:02d}.png"
                image.crop((left, top, left + panel_width, top + panel_height)).save(output)
                paths.append(output)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Split a 2×2 storyboard into 4:3 panels.")
    parser.add_argument("input", type=Path, help="Storyboard image path")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--prefix", default="page", help="Output name prefix")
    parser.add_argument("--start-index", type=int, default=1, help="First page number for this board")
    parser.add_argument("--count", type=int, default=4, help="Number of populated panels in this board")
    parser.add_argument("--gutter", type=int, default=0, help="Equal horizontal and vertical gutter in pixels")
    parser.add_argument("--aspect-ratio", default="4:3", help="Required panel ratio, default 4:3")
    args = parser.parse_args()
    try:
        ratio_width, ratio_height = (int(part) for part in args.aspect_ratio.split(":"))
    except ValueError as exc:
        parser.error("--aspect-ratio must be formatted as WIDTH:HEIGHT")
        raise exc  # pragma: no cover
    for path in split_storyboard(
        args.input, args.output_dir, args.prefix, args.gutter,
        args.start_index, args.count, (ratio_width, ratio_height),
    ):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
