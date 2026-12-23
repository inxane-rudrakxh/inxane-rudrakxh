#!/usr/bin/env python3
"""Clip generated arcade SVGs to the profile's rounded card shape."""
import re
import sys
from pathlib import Path


OUT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dist")
OPEN_SVG = re.compile(r"<svg\b[^>]*>")
DIMENSION = re.compile(r'\b(width|height)="([\d.]+)"')


for path in sorted(OUT_DIR.glob("galaga-contribution-graph*.svg")):
    svg = path.read_text()
    opening = OPEN_SVG.search(svg)
    if not opening:
        raise SystemExit(f"No SVG root in {path}")

    dimensions = dict(DIMENSION.findall(opening.group(0)))
    width, height = dimensions.get("width"), dimensions.get("height")
    if not width or not height:
        raise SystemExit(f"No SVG width/height in {path}")

    closing_at = svg.rfind("</svg>")
    if closing_at < opening.end():
        raise SystemExit(f"No SVG closing tag in {path}")

    clip = (
        '<defs><clipPath id="profile-card-corners" clipPathUnits="userSpaceOnUse">'
        f'<rect width="{width}" height="{height}" rx="14" ry="14"/>'
        '</clipPath></defs><g clip-path="url(#profile-card-corners)">'
    )
    svg = svg[:opening.end()] + clip + svg[opening.end():closing_at] + "</g>" + svg[closing_at:]
    path.write_text(svg)
    print(f"rounded corners: {path}")
