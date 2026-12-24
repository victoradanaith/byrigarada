"""Copy the Thai tarot meanings (upright and reversed) into smith-waite/index.html.

The meanings are written by hand in the rigarada-oracle repo (data/tarot-upright.txt and
data/tarot-reversed.txt). Each Smith Waite card gets its Thai name (name_en) plus "up" and
"rev" lists of [label, text] rows, which the large card view shows when a card is tapped.

Usage: python3 tools/sw_meanings.py <path to rigarada-oracle repo>   (run from this repo's root)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORACLE = Path(sys.argv[1]) / "data"
PAGE = ROOT / "smith-waite" / "index.html"
UP_LABELS = ["คำสำคัญ", "ความหมาย", "ความรัก", "การงาน", "อาชีพ", "การเงิน", "สุขภาพและจิตใจ", "คำแนะนำ"]
REV_LABELS = ["คำสำคัญ", "ความหมาย", "ความรัก", "การงาน", "อาชีพ", "การเงิน", "สุขภาพและจิตใจ", "คำแนะนำ"]


def read(name, n):
    rows = []
    for line in (ORACLE / f"tarot-{name}.txt").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            parts = [x.strip() for x in line.split("|")]
            assert len(parts) == n and all(parts), line
            rows.append(parts)
    assert len(rows) == 78, name
    return rows


up, rev = read("upright", 10), read("reversed", 10)
html = PAGE.read_text(encoding="utf-8")
m = re.search(r"^const DECKS=(.*);$", html, re.M)
decks = json.loads(m.group(1))
cards = decks[0]["cards"]
assert len(cards) == 78
for card, u, r in zip(cards, up, rev):
    # the two lists follow the same order; check by English name
    assert card["name_th"] == u[1] == r[1], (card["name_th"], u[1], r[1])
    card["name_en"] = u[0]
    card["up"] = [[k, v] for k, v in zip(UP_LABELS, u[2:])]
    card["rev"] = [[k, v] for k, v in zip(REV_LABELS, r[2:])]
js = json.dumps(decks, ensure_ascii=False).replace("</", "<\\/")
html = html[:m.start(1)] + js + html[m.end(1):]
PAGE.write_text(html, encoding="utf-8")
print(f"added upright and reversed meanings to {len(cards)} cards")
