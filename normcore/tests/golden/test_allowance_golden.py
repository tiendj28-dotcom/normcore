"""Golden FEAT-040: phụ cấp theo Nghị định 192 so với docs/golden/golden_allowance.py (AMD-ND192-01 mục 10, 11)."""

import unittest
from datetime import date
from decimal import Decimal as D

from normcore.costing import allocation, engine, reconcile
from normcore.costing import allowance as al
from normcore.tests.golden import allowance_fixture as fx
from normcore.tests.golden.allowance_fixture import GROUP, ga

ON = ga.COSTING_DATE


class TestAllowanceRates(unittest.TestCase):
	def test_golden_tu_kiem(self):
		self.assertTrue(ga.check())

	def test_bo_muc_nap_san_bang_golden(self):
		for mine, want in zip(al.STATE_SETS, fx.STATE_SETS, strict=True):
			self.assertEqual(
				(mine.start, mine.end, mine.cap, mine.surgery, mine.oncall, mine.meal),
				(want.start, want.end, want.cap, want.surgery, want.oncall, want.meal),
			)
			self.assertEqual(len(mine.surgery), 24)

	def test_TC_ALW_07_muc_ap_dung_bon_nhom(self):
		for n, group in GROUP.items():
			with self.subTest(group=group):
				p1 = al.applied_rate(ON, group, "P1", al.CHINH, fx.sets(True))
				t2 = al.applied_rate(ON, group, "T2", al.CHINH, fx.sets(True))
				self.assertEqual((p1, t2), (D(300000) if n in (1, 2) else D(250000), D(35000)))
				for cls, role in ga.STATE_SETS[1]["surgery"]:
					for own in (True, False):
						self.assertEqual(
							al.applied_rate(ON, group, cls, role, fx.sets(own)),
							ga.applied_rate(ON, n, cls, role, ga.HOSPITAL_SET if own else None),
						)

	def test_TC_ALW_08_ngay_chuyen_giao(self):
		for day, want in ((date(2026, 7, 14), D(125000)), (date(2026, 7, 15), D(250000))):
			self.assertEqual(al.applied_rate(day, "Nhóm 3", "P1", al.CHINH, fx.sets(False)), want)
			self.assertEqual(ga.applied_rate(day, 3, "P1", ga.CHINH), want)
		self.assertIsNone(al.applied_rate(date(2024, 12, 31), "Nhóm 3", "P1", al.CHINH, fx.sets(False)))

	def test_TC_ALW_11_so_nguoi_toi_da(self):
		q, gross, net, state = al.allowance_line(6, 5, D(180000), D(0))
		self.assertEqual((q, gross, net, state), ga.allowance_line(D(6), D(5), D(180000), D(0)))
		self.assertEqual((q, gross, state), (D(5), D(900000), D(0)))

	def test_TC_ALW_19_he_so_quy_truc(self):
		want = {
			"DB_I": ("2.807692", "1.524314"),
			"II": ("2.809524", "1.524602"),
			"CON_LAI": ("2.812500", "1.525070"),
		}
		for fac, values in want.items():
			for year, v in zip((2025, 2026), values, strict=True):
				with self.subTest(fac=fac, year=year):
					got = al.oncall_factor(year, ON, "Nhóm 3", fx.FACILITY[fac], fx.sets(False))
					self.assertEqual(got, D(v))
					self.assertEqual(got, ga.oncall_factor(year, ON, 3, fac))
		self.assertIsNone(al.oncall_factor(2024, ON, "Nhóm 3", "II", fx.sets(False)))

	def test_muc_binh_quan_nam_theo_doan_bang_theo_ngay(self):
		for n, group in GROUP.items():
			for cls, role in (("P1", al.CHINH), ("P1", al.PHU), ("T2", al.CHINH), ("T2", al.GIUP_VIEC)):
				for own in (True, False):
					self.assertEqual(
						al.average_rate(2026, group, cls, role, fx.sets(own)),
						ga.average_rate(2026, n, cls, role, ga.HOSPITAL_SET if own else None),
					)

	def test_loi_bo_muc_don_vi_bang_golden(self):
		for n, group in GROUP.items():
			mine = al.rate_set_errors(fx.OWN, group, fx.STATE_SETS)
			self.assertEqual(mine, ga.rate_set_errors(ga.HOSPITAL_SET, n, ga.FACILITY))
			for amount in (D(300000), D(325000), D(400000)):
				raw = {**ga.HOSPITAL_SET, "surgery": {}, "oncall": amount}
				self.assertEqual(
					al.rate_set_errors(fx.rate_set(raw, al.HOSPITAL), group, fx.STATE_SETS),
					ga.rate_set_errors(raw, n, ga.FACILITY),
				)


class TestAllowanceScenarios(unittest.TestCase):
	maxDiff = None

	def _check(self, name, expected):
		out, fin, rows = fx.run(name)
		want = fx.golden_run(name)
		for s, w in want["services"].items():
			with self.subTest(scenario=name, service=s):
				r = fin[s]
				self.assertEqual(r.direct_by_category["LABOR"], w["labor"])
				self.assertEqual(r.direct_by_category.get("LABOR_SURGERY", D(0)), w["allow"])
				self.assertEqual(r.surgery_state_funded, w["state"])
				self.assertEqual(r.alloc_by_category["LABOR"], w["al_labor"])
				self.assertEqual(r.alloc_by_category.get("LABOR_ONCALL", D(0)), w["al_on"])
				self.assertEqual(
					(r.price.full_cost, r.price.calculated_price, r.price.rounded_price),
					(w["full"], w["calc"], w["price"]),
				)
		for s, (allow, full, price) in expected.items():
			r = fin[s]
			self.assertEqual(
				(r.direct_by_category.get("LABOR_SURGERY", D(0)), r.price.full_cost, r.price.rounded_price),
				(D(allow), D(full), D(price)),
			)
		self.assertEqual(out.warnings, [])
		surgery = [x for x in rows if x.cost_category == "LABOR_SURGERY"]
		self.assertEqual(
			[(x.costed, x.accounting, x.variance_pct, x.over_tolerance) for x in surgery], [want["recon"]]
		)
		self.assertNotIn("LABOR_ONCALL", {x.cost_category for x in rows})
		return fin

	def test_TC_ALW_12_kich_ban_A(self):
		self._check(
			"A", {"DV-PT-1": (1540000, "2764653.60", 2902900), "DV-TT-1": (69000, "140155.00", 147200)}
		)

	def test_TC_ALW_13_kich_ban_B(self):
		self._check(
			"B", {"DV-PT-1": (1750000, "2974653.60", 3123400), "DV-TT-1": (65000, "136155.00", 143000)}
		)

	def test_TC_ALW_14_kich_ban_C(self):
		self._check(
			"C", {"DV-PT-1": (924000, "2148653.60", 2256100), "DV-TT-1": (39000, "110155.00", 115700)}
		)

	def test_TC_ALW_15_kich_ban_D(self):
		self._check("D", {"DV-PT-1": (0, "1224653.60", 1285900), "DV-TT-1": (0, "71155.00", 74700)})

	def test_TC_ALW_16_dich_vu_khong_phu_cap_giu_gia(self):
		for name in "ABCD":
			_, fin, _ = fx.run(name)
			self.assertEqual(fin["DV-KB-1"].price.full_cost, D("30191.65"))
			self.assertEqual(fin["DV-KB-1"].price.rounded_price, D(31700))
			self.assertEqual(
				(fin["DV-NG-1"].price.full_cost, fin["DV-NG-1"].price.rounded_price),
				(D("46349.20"), D(48700)),
			)
		for s in ga.SERVICES:
			with_, without = fx.service_input(s, 1, False), fx.service_input(s, 1, False, per_case=False)
			self.assertEqual(
				allocation.service_drivers(with_, "K10"), allocation.service_drivers(without, "K10")
			)

	def test_TC_ALW_20_kich_ban_E(self):
		fin = self._check(
			"E", {"DV-PT-1": (924000, "1970197.33", 2068700), "DV-NG-1": (0, "59237.71", 62200)}
		)
		got = {s: r.alloc_by_category.get("LABOR_ONCALL", D(0)) for s, r in fin.items()}
		self.assertEqual(got, {"DV-NG-1": D("20324.19"), "DV-PT-1": D(0), "DV-TT-1": D(0), "DV-KB-1": D(0)})
		_, no_mark, _ = fx.run("E", receivers=())
		_, c, _ = fx.run("C")
		self.assertEqual(
			{s: r.price.full_cost for s, r in no_mark.items()}, {s: r.price.full_cost for s, r in c.items()}
		)

	def test_TC_ALW_21_doi_soat_phu_cap(self):
		want = {
			"A": ("716020548.05", 700000000, "2.29"),
			"B": ("759335616.55", 760000000, "-0.09"),
			"C": ("710431506.95", 690000000, "2.96"),
			"D": ("716020548.05", 690000000, "3.77"),
		}
		for name, (costed, acc, pct) in want.items():
			_, _, rows = fx.run(name)
			row = next(x for x in rows if x.cost_category == "LABOR_SURGERY")
			self.assertEqual(
				(row.costed, row.accounting, row.variance_pct, row.over_tolerance),
				(D(costed), D(acc), D(pct), False),
			)
		for whole in (True, False):  # số đã tính bằng 0: lệch -100%, vượt cả hai chiều
			_, _, rows = fx.run("A", per_case=False, whole_hospital=whole)
			row = next(x for x in rows if x.cost_category == "LABOR_SURGERY")
			self.assertEqual((row.variance_pct, row.over_tolerance), (D("-100.00"), True))
			line = {"cost_category": "LABOR_SURGERY", "over_tolerance": 1, "display_only": row.display_only}
			self.assertEqual(
				reconcile.lock_blockers([line]),
				["Phụ cấp phẫu thuật, thủ thuật · toàn phạm vi"] if whole else [],
			)

	def test_TC_ALW_23_dong_phu_kich_ban_C(self):
		_, fin, _ = fx.run("C")
		ln = next(x for x in fin["DV-PT-1"].lines if x.allowance_role == al.PHU)
		self.assertEqual(
			(ln.applied_qty, ln.unit_rate, ln.state_rate, ln.gross_amount, ln.state_funded_amount, ln.amount),
			(D(5), D(180000), D(180000), D(900000), D(360000), D(540000)),
		)
		self.assertEqual((ln.allowance_class, ln.cost_category), ("P1", "LABOR_SURGERY"))
		self.assertEqual(engine.group_explanation([ln])[0]["component"], "LABOR")
