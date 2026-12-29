"""NORM-115 T08 (TD 4.5; L4, G45; ASM-NORM115-06, CF-NORM115-01): lý do "dưới giá thành"."""

from decimal import Decimal

from normcore.benchmark import proposal as p


def item(full, calc, rounded, proposed):
	return {
		"full_cost": Decimal(full),
		"calculated_price": Decimal(calc),
		"rounded_price": Decimal(rounded),
		"proposed_price": Decimal(proposed),
	}


def test_do_lam_tron():
	assert p.below_cost_reason(item("91942", "91942", "91900", "91900")) == "rounding"


def test_do_gia_de_xuat():
	assert p.below_cost_reason(item("287745.46", "302133", "302100", "280000")) == "price"


def test_khong_duoi_gia_thanh():
	assert p.below_cost_reason(item("88170", "92578", "92600", "92600")) is None


def test_gia_tinh_thap_hon_gia_thanh_la_do_gia():
	assert p.below_cost_reason(item("100000", "99000", "99000", "99000")) == "price"


def test_chenh_lech_voi_gia_thanh():
	out = p.cost_gap(item("287745.46", "302133", "302100", "280000"))
	assert out["below_cost_gap"] == Decimal("7745.46")
	assert out["diff_vs_cost"] == Decimal("-7745.46")
	assert out["diff_vs_cost_pct"] == Decimal("-2.69")


def test_chenh_lech_thieu_gia_thanh():
	out = p.cost_gap({"full_cost": None, "proposed_price": Decimal("1")})
	assert out == {"below_cost_gap": None, "diff_vs_cost": None, "diff_vs_cost_pct": None}
