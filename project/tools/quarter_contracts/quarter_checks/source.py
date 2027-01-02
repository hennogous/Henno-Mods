"""Lock the mechanical portion of a Quarter page independently of layout."""
import hashlib
from pathlib import Path
import re


def design_digest(path: Path, *, materials_only: bool = False) -> str:
    """Ignore editorial front matter and introductions before the materials table.

    The table starts the design. Keep numbered stage headings, rules,
    indented exceptions, eligibility italics and the Mills' placement paragraph.
    Never silently skip a gameplay list placed before the table.
    """
    text = path.read_text(encoding="utf-8-sig")
    body = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)
    # Optional on-page headings do not change a rule or its stage.
    body = re.sub(r"(?m)^#{3,6}[ \t]+.*$", "", body)
    start = re.search(r"(?m)^[ \t]*(?:\||#|[-*+] |\d+\. )", body)
    if not start or not start[0].lstrip().startswith("|"):
        raise ValueError(f"{path}: expected the materials table before the rules")
    rules = body[start.start():]
    if materials_only:
        # A materials-only transcription owns the first table, including
        # animal eligibility. Its fingerprint must not include building prose.
        rules = re.split(r"\n(?![ \t]*\|)", rules, maxsplit=1)[0]
    lines = []
    section = 0
    for block in re.split(r"\n[ \t]*\n", rules):
        # Stage introductions and captions are editorial. Treat an entire
        # paragraph as a unit so wrapping an exchange cannot hide its tail.
        # The Mills' placement paragraph is a rule in both the page and card.
        structural = re.search(r"(?m)^[ \t]*(?:\||#|[-*+] |\d+\. |---$)", block)
        if not structural and section and not (path.stem == "bakers" and section == 2):
            continue
        for line in block.splitlines():
            if not line.strip():
                continue
            heading = re.match(r"^## ([1-4])\. ", line)
            if heading:
                section = int(heading[1])
            if line.startswith("|"):
                # Preserve animal eligibility and the underlying resource.
                line = line.replace("Wool (Sheep)", "Sheep").replace("Dairy (Cattle)", "Cattle")
                line = "|".join(cell.strip() for cell in line.split("|"))
            # Keep list depth and every rule, regardless of bullet style.
            lines.append(re.sub(r"^([ \t]*)[-+] ", r"\1* ", line.rstrip()))
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
