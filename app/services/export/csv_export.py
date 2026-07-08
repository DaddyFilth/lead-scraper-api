"""CSV export utility."""
import csv
from pathlib import Path


def export_csv(rows: list[dict], filename: str) -> str:
    """Write leads to CSV and return path."""
    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)
    path = out_dir / filename
    if not rows:
        path.write_text("")
        return str(path)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return str(path)
