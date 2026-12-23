"""Derive the website images from the profile banner.

The banner is solved and drawn by banner/build.py in github.com/ermaljsx/ermaljsx.
This script crops it to the storage layout, because the website shows the name as
real text, and makes the preview card that social networks show for the link.

    python assets/build_assets.py ../ermaljsx-profile/banner

Needs resvg_py for the card.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
FULL_VIEW = 'viewBox="0 0 1200 330"'
LAYOUT_VIEW = 'viewBox="588 12 566 312"'
LEFT_HALF = ('<rect x="1" y="1"', '<text x="48"', '<text x="50"')

ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#0072B2"/>
<text x="32" y="42" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="29" font-weight="700" text-anchor="middle" fill="#fff">EB</text>
</svg>
"""


def layout_only(svg: str) -> list[str]:
    """Banner lines without the panel and the four text lines on the left."""
    lines = svg.splitlines()
    kept = [line for line in lines if not line.startswith(LEFT_HALF)]
    if len(lines) - len(kept) != 5 or FULL_VIEW not in lines[0]:
        raise ValueError("the banner markup changed, update this script")
    return kept


def crop(svg: str) -> str:
    text = "\n".join(layout_only(svg)) + "\n"
    text = text.replace(FULL_VIEW, LAYOUT_VIEW)
    return text.replace("Ermal Belul, operations research scientist", "Ten products finding their storage slots")


def card(still: str) -> str:
    """A 1200 by 630 card: name on the left, solved layout on the right."""
    body = "\n".join(line for line in layout_only(still)[1:-1] if not line.startswith(("<title", "<desc")))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" font-family="Segoe UI, Helvetica, Arial, sans-serif">
<rect width="1200" height="630" fill="#f6f8fa"/>
<text x="66" y="312" font-size="82" font-weight="700" fill="#1f2328">Ermal Belul</text>
<text x="70" y="364" font-size="28" fill="#59636e">Operations research scientist, PhD</text>
<g transform="translate(576 160) scale(1.05) translate(-604 -32)">
{body}
</g>
</svg>
"""


def main() -> None:
    banner = Path(sys.argv[1] if len(sys.argv) > 1 else "../ermaljsx-profile/banner")
    for name in ("light", "dark", "light-still", "dark-still"):
        svg = (banner / f"{name}.svg").read_text(encoding="utf-8")
        (HERE / f"layout-{name}.svg").write_text(crop(svg), encoding="utf-8", newline="\n")
    (HERE / "icon.svg").write_text(ICON, encoding="utf-8", newline="\n")

    import resvg_py

    still = (banner / "light-still.svg").read_text(encoding="utf-8")
    png = resvg_py.svg_to_bytes(svg_string=card(still), width=1200, height=630)
    (HERE / "card.png").write_bytes(bytes(png))
    print("wrote", ", ".join(sorted(p.name for p in HERE.glob("*.*"))))


if __name__ == "__main__":
    main()
