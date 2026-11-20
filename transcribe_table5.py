"""Transcribe Table 5 (ablation study) from the article's JATS XML into table5_ablation.csv.

Needs sources/10.3390--s26072072.xml (Europe PMC open-access full text, not redistributed).
Keeps the paper's own column names and every row; the text of each cell is copied as printed.
Run:  python transcribe_table5.py
"""

import csv
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
XML = HERE / "sources" / "10.3390--s26072072.xml"


def text(el):
    s = "".join(el.itertext())
    return re.sub(r"\s+", " ", s).strip()


def main():
    if not XML.exists():
        sys.exit(f"missing {XML}")
    root = ET.parse(XML).getroot()
    tw = [t for t in root.iter("table-wrap") if t.get("id") == "sensors-26-02072-t005"][0]
    rows = [[text(c) for c in tr if c.tag in ("th", "td")] for tr in tw.iter("tr")]
    with open(HERE / "table5_ablation.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    print(f"wrote table5_ablation.csv: {len(rows) - 1} rows, columns {rows[0]}")


if __name__ == "__main__":
    main()
