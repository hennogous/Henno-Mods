"""Build the offline Grand Eras atlas using the two original tree screenshots.

    python build.py atlas.html --trees technologies.png civics.png
    python build.py atlas.html --from-atlas atlas.html

Each index line is a stable node ID (starting at 1) used by the flow and links
in the template. Edit a node in place when moving it between trees. Coordinates
refer to the top left of each card on a tree scaled to 6000 pixels wide.
"""

import argparse
import base64
from pathlib import Path
import re
import struct


ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--trees", nargs=2, type=Path, metavar=("TECH", "CIVICS"))
    source.add_argument("--from-atlas", type=Path, help="Reuse the embedded PNGs from a previous build")
    args = parser.parse_args()

    if args.trees:
        images = [path.read_bytes() for path in args.trees]
    else:
        previous = args.from_atlas.read_text(encoding="utf-8")
        images = [base64.b64decode(data, validate=True) for data in
                  re.findall(r'<img id="img[TC]" [^>]*src="data:image/png;base64,([^"]+)"', previous)]
    if len(images) != 2:
        parser.error("Expected both tree images in the source atlas")

    html = (ROOT / "atlas.template.html").read_text(encoding="utf-8")
    index = (ROOT / "index.txt").read_text(encoding="utf-8").strip()
    html = html.replace("__INDEX__", index)
    for token, image, width in zip(("__TECH__", "__CIV__"), images, (17419, 16229)):
        if not image.startswith(b"\x89PNG\r\n\x1a\n") or image[16:24] != struct.pack(">II", width, 695):
            parser.error(f"Expected a {width} x 695 PNG for {token}")
        html = html.replace(token, base64.b64encode(image).decode("ascii"))
    args.output.write_text(html, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
