"""NORM-99 (H-04, NFR-USE-001): bản dịch vi cho chuỗi trang đăng nhập/email của Frappe v16 (TD 2.4)."""

import csv
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
TD = REPO / "docs/features/NORM-99/technical-design.md"
CSV_99 = REPO / "normcore/translations/vi.d/NORM-99.csv"


def _bang_2_4() -> dict:
	text = TD.read_text(encoding="utf-8")
	part = text.split("### 2.4", 1)[1].split("### 2.5", 1)[0]
	rows = {}
	for line in part.splitlines():
		cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
		if (
			line.startswith("|")
			and len(cells) == 3
			and not re.match(r"^:?-+", cells[0])
			and cells[0] != "Nơi (v16)"
		):
			rows[cells[1]] = cells[2]
	return rows


def _doc_csv(path: Path) -> dict:
	with path.open(encoding="utf-8", newline="") as f:
		return {r[0]: r[1] for r in csv.reader(f) if r}


def test_NORM99_ban_dich_v16_du():
	expected = _bang_2_4()
	assert len(expected) == 35, len(expected)
	got = _doc_csv(CSV_99)
	for src, vi in expected.items():
		assert src in got, f"thiếu chuỗi: {src}"
		assert got[src].strip() and got[src] != src, src
		assert got[src] == vi, src
	merged = REPO / "normcore/translations/vi.csv"
	if merged.exists():  # vi.csv là tệp sinh (NORM-60), không commit
		assert set(expected) <= set(_doc_csv(merged))
