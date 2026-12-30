"""Lock the mechanical portion of a Quarter page independently of layout."""
import hashlib
from pathlib import Path
import re


def design_digest(path: Path) -> str:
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
    lines = []
    for line in body[start.start():].splitlines():
        if not line.strip():
            continue
        if line.startswith("|"):
            # Display aliases only. Keep the underlying resource and animal
            # eligibility unchanged, e.g. *Wool (Sheep)* remains *Sheep*.
            line = line.replace("Wool (Sheep)", "Sheep").replace("Dairy (Cattle)", "Cattle")
            line = "|".join(cell.strip() for cell in line.split("|"))
        lines.append(line.rstrip())
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
