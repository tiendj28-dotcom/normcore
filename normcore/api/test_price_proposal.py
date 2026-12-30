"""FEAT-030: API phương án giá (FR-PRICE-001..010, FR-OUT-007)."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import price_compare
from normcore.api import price_proposal as api
from normcore.benchmark import proposal as pr
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import make_user

DT = "NC Price Proposal"


class ProposalCase(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.fin = make_user(pf.FIN_USER, "NC Finance")
		self.aud = make_user("aud.n84@normcore.test", "NC Auditor")
		self.dir = make_user("dir.n84@normcore.test", "NC Director")
		self.head = make_user("head.n84@normcore.test", "NC Department Head")
		self.cons = make_user("cons.n84@normcore.test", "NC Consultant")
		self.run, self.params, self.dept = pf.make_locked_golden_run(self.fin)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _create(self, costing_run=None, **kw):
		frappe.set_user(self.fin)
		name = api.create_proposal(costing_run or self.run.name, **kw)["name"]
		frappe.set_user("Administrator")
		return name

	def _item(self, name, service):
		return next(i for i in frappe.get_doc(DT, name).items if i.technical_service == service)


class TestProposalCreate(ProposalCase):
	def test_TC_PRICE_01_lap_tu_lan_tinh_khoa(self):
		name = self._create()
		frappe.set_user(self.fin)
		data = api.get_proposal(name)
		frappe.set_user("Administrator")
		items = {i["technical_service"]: i for i in data["items"]}
		self.assertEqual(len(items), 2)
		self.assertEqual(float(items["DV-TEST-A"]["proposed_price"]), 302100)
		self.assertEqual(float(items["DV-TEST-B"]["proposed_price"]), 92600)
		self.assertEqual(float(items["DV-TEST-A"]["full_cost"]), 287745.46)
		for i in items.values():
			self.assertEqual(float(i["proposed_price"]), float(i["rounded_price"]))
			self.assertEqual(i["below_cost"], 0)
		self.assertEqual(data["doc"]["workflow_state"], pr.DRAFT)
		self.assertEqual(data["approval_authority"], "Bệnh viện")
		# trung vị tham chiếu khớp thống kê của Bàn so sánh giá (FEAT-028)
		frappe.set_user(self.fin)
		cmp = {r["technical_service"]: r for r in price_compare.get_comparison(self.run.name)["rows"]}
		frappe.set_user("Administrator")
		for svc, i in items.items():
			self.assertEqual(i["benchmark_count"], cmp[svc]["count"])
			self.assertEqual(i["benchmark_median"] or None, cmp[svc]["median"])  # Currency rỗng lưu 0
		self.assertEqual(data["summary"], {"count": 2, "adjusted": 0, "below_cost": 0, "unacked": 0})

	def test_NORM115_T10_tac_dong_doanh_thu(self):
		"""ASM-NORM115-24: (giá đề xuất - giá hiện hành) x sản lượng; thiếu giá hiện hành thì để trống."""
		name = self._create()
		doc = frappe.get_doc(DT, name)
		service = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		service.append(
			"approved_prices",
			{
				"price_category": doc.price_category,
				"price": 300000,
				"effective_date": "2020-01-01",
				"price_proposal": "PA-CU",
			},
		)
		service.flags.ignore_permissions = True
		service.flags.price_history_write = True
		service.flags.ignore_links = True  # phương án cũ không cần có thật
		service.save()
		volume = frappe.db.get_value(
			"NC Service Volume",
			{
				"technical_service": "DV-TEST-A",
				"fiscal_year": self.run.fiscal_year,
				"scenario": self.run.volume_scenario,
			},
			"volume",
		)
		frappe.set_user(self.fin)
		data = api.get_proposal(name)
		items = {i["technical_service"]: i for i in data["items"]}
		self.assertGreater(volume, 0)
		self.assertEqual(float(items["DV-TEST-A"]["revenue_impact"]), 2100 * volume)
		self.assertIsNone(items["DV-TEST-B"]["revenue_impact"])
		self.assertEqual(float(data["revenue"]["total"]), 2100 * volume)
		self.assertEqual((data["revenue"]["known"], data["revenue"]["count"]), (1, 2))
		frappe.set_user(self.cons)  # không có quyền đọc sản lượng
		self.assertIsNone(api.get_proposal(name)["revenue"])

	def test_TC_PRICE_01_lan_tinh_chua_khoa_bi_tu_choi(self):
		frappe.db.set_value("NC Costing Run", self.run.name, "status", "Đã tính")
		frappe.set_user(self.fin)
		with self.assertRaises(frappe.ValidationError):
			api.create_proposal(self.run.name)

	def test_tao_phuong_an_can_quyen(self):
		for user in (self.aud, self.dir, self.cons, self.head):
			frappe.set_user(user)
			with self.assertRaises(frappe.PermissionError):
				api.create_proposal(self.run.name)

	def test_get_proposal_can_quyen_doc(self):
		name = self._create()
		clin = make_user("clin.n84@normcore.test", "NC Clinician")
		frappe.set_user(clin)
		with self.assertRaises(frappe.PermissionError):
			api.get_proposal(name)


class ActionCase(ProposalCase):
	"""Dựng phương án có hai khoa (ASM-030-16) hoặc một khoa."""

	def setUp(self):
		super().setUp()
		self.head2 = make_user("head2.n84@normcore.test", "NC Department Head")
		self.head3 = make_user("head3.n84@normcore.test", "NC Department Head")
		from normcore.core import permissions
		from normcore.tests.utils import make_base

		make_base("DV-N84-Z", "KHOA-TEST-2")
		make_base("DV-N84-Y", "KHOA-N84-Y")
		permissions.assign_department(self.head, self.dept)
		permissions.assign_department(self.head2, "KHOA-TEST-2")
		permissions.assign_department(self.head3, "KHOA-N84-Y")
		frappe.db.set_value("NC Department", self.dept, "head_user", self.head)
		frappe.db.set_value("NC Department", "KHOA-TEST-2", "head_user", self.head2)

	def _two_departments(self):
		cost = frappe.db.get_value(
			"NC Service Cost", {"costing_run": self.run.name, "technical_service": "DV-TEST-B"}
		)
		frappe.db.set_value("NC Service Cost", cost, "department", "KHOA-TEST-2")

	def _act(self, user, name, action, **kw):
		frappe.set_user(user)
		try:
			return api.apply_action(name, action, **kw)
		finally:
			frappe.set_user("Administrator")

	def _state(self, name):
		return frappe.db.get_value(DT, name, "workflow_state")

	def _submitted(self, apply_from="2027-01-01", edit=None):
		name = self._create(apply_from=apply_from)
		if edit:
			doc = frappe.get_doc(DT, name)
			for row in doc.items:
				if row.technical_service in edit:
					row.proposed_price, row.adjustment_basis = edit[row.technical_service]
			frappe.set_user(self.fin)
			doc.save()
			frappe.set_user("Administrator")
		self._act(self.fin, name, "Gửi duyệt")
		return name

	def _to_director(self, **kw):
		name = self._submitted(**kw)
		self._act(self.head, name, "Xác nhận")
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		return name

	def _grant_all(self, user, department):
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": user,
				"allow": "NC Department",
				"for_value": department,
				"apply_to_all_doctypes": 1,
			}
		).insert(ignore_permissions=True)
		frappe.clear_cache(user=user)

	def _logs(self, user, name):
		return frappe.get_all("Notification Log", {"for_user": user, "document_name": name}, pluck="subject")


class TestProposalActions(ActionCase):
	def test_TC_PRICE_02_thieu_can_cu_tu_choi_gui(self):
		name = self._create(apply_from="2027-01-01")
		doc = frappe.get_doc(DT, name)
		doc.items[0].proposed_price = 295000
		frappe.set_user(self.fin)
		doc.save()
		with self.assertRaises(frappe.ValidationError) as cm:
			api.apply_action(name, "Gửi duyệt")
		frappe.set_user("Administrator")
		msg = str(cm.exception)
		self.assertIn("DV-TEST-A", msg)
		self.assertIn("căn cứ", msg)
		self.assertEqual(self._state(name), pr.DRAFT)
		doc = frappe.get_doc(DT, name)
		doc.items[0].adjustment_basis = "Theo hội đồng giá"
		frappe.set_user(self.fin)
		doc.save()
		frappe.set_user("Administrator")
		self.assertEqual(self._act(self.fin, name, "Gửi duyệt"), {"workflow_state": pr.WAIT_DEPT})
		self.assertEqual(self._state(name), pr.WAIT_DEPT)

	def test_gui_duyet_loai_benh_vien_can_ngay_ap_dung(self):
		name = self._create()
		with self.assertRaises(frappe.ValidationError) as cm:
			self._act(self.fin, name, "Gửi duyệt")
		self.assertIn("ngày áp dụng", str(cm.exception))

	def test_TC_PRICE_03_duoi_gia_thanh_can_xac_nhan_dong(self):
		name = self._to_director(edit={"DV-TEST-A": (280000, "Giá cạnh tranh theo vùng")})
		row_a = self._item(name, "DV-TEST-A")
		self.assertEqual(row_a.below_cost, 1)
		self.assertAlmostEqual(row_a.full_cost, 287745.46, places=2)
		with self.assertRaises(frappe.ValidationError) as cm:
			self._act(self.dir, name, "Phê duyệt")
		self.assertIn("DV-TEST-A", str(cm.exception))
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		self.assertEqual(self._item(name, "DV-TEST-A").director_ack, 0)
		# xác nhận nhầm dòng không dưới giá thành thì vẫn bị từ chối
		with self.assertRaises(frappe.ValidationError):
			self._act(self.dir, name, "Phê duyệt", acknowledged=[self._item(name, "DV-TEST-B").name])
		self._act(self.dir, name, "Phê duyệt", acknowledged=[row_a.name])
		self.assertEqual(self._state(name), pr.APPROVED)
		self.assertEqual(self._item(name, "DV-TEST-A").director_ack, 1)

	def test_TC_PRICE_04_hai_khoa_xac_nhan_lan_luot(self):
		self._two_departments()
		name = self._submitted()
		self.assertEqual(self._state(name), pr.WAIT_DEPT)
		self.assertEqual(len(frappe.get_doc(DT, name).department_confirmations), 2)
		self.assertTrue(any("chờ khoa xác nhận" in s for s in self._logs(self.head, name)))
		self.assertTrue(any("chờ khoa xác nhận" in s for s in self._logs(self.head2, name)))
		# trưởng khoa của khoa không có dòng, Finance: không xác nhận được
		for user in (self.head3, self.fin, self.dir):
			with self.assertRaises(frappe.PermissionError):
				self._act(user, name, "Xác nhận")
		self._act(self.head, name, "Xác nhận", note="Đồng ý")
		self.assertEqual(self._state(name), pr.WAIT_DEPT)
		done = [c for c in frappe.get_doc(DT, name).department_confirmations if c.confirmed_by]
		self.assertEqual([c.department for c in done], [self.dept])
		with self.assertRaises(frappe.PermissionError):  # khoa đã xác nhận rồi
			self._act(self.head, name, "Xác nhận")
		self.assertFalse(self._logs(self.dir, name))
		self._act(self.head2, name, "Xác nhận")
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		self.assertTrue(any("chờ phê duyệt" in s for s in self._logs(self.dir, name)))

	def test_TC_PRICE_05_duyet_ghi_lich_su_gia(self):
		svc = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		svc.flags.price_history_write = True
		svc.append(
			"approved_prices",
			{
				"price_category": "PC-GOLD",
				"price": 290000,
				"effective_date": "2026-01-01",
				"price_proposal": self._create(),
			},
		)
		svc.save(ignore_permissions=True)
		name = self._to_director(apply_from="2027-01-01")
		self._act(self.dir, name, "Phê duyệt")
		self.assertEqual(self._state(name), pr.APPROVED)
		hist = frappe.get_doc("NC Technical Service", "DV-TEST-A").approved_prices
		self.assertEqual(len(hist), 2)
		old, new = sorted(hist, key=lambda r: str(r.effective_date))
		self.assertEqual((float(old.price), str(old.effective_date)), (290000.0, "2026-01-01"))
		self.assertEqual(
			(float(new.price), str(new.effective_date), new.price_proposal), (302100.0, "2027-01-01", name)
		)
		b = frappe.get_doc("NC Technical Service", "DV-TEST-B").approved_prices
		self.assertEqual([float(r.price) for r in b], [92600.0])
		# khóa: sửa dòng bị chặn
		doc = frappe.get_doc(DT, name)
		doc.items[0].proposed_price = 1
		frappe.set_user(self.fin)
		with self.assertRaises(frappe.ValidationError):
			doc.save()

	def test_TC_PRICE_06_cap_tham_quyen_ghi_ket_qua(self):
		frappe.db.set_value("NC Price Category", "PC-GOLD", "approval_authority", pr.AUTHORITY)
		name = self._to_director(apply_from=None)
		self._act(self.dir, name, "Phê duyệt")
		self.assertEqual(self._state(name), pr.WAIT_AUTHORITY)
		self.assertEqual(frappe.get_doc("NC Technical Service", "DV-TEST-A").approved_prices, [])
		self.assertTrue(any("chờ trình" in s for s in self._logs(self.fin, name)))
		rows = {i.technical_service: i.name for i in frappe.get_doc(DT, name).items}
		prices = {rows["DV-TEST-A"]: 300000, rows["DV-TEST-B"]: 90000}
		for user in (self.dir, self.aud, self.cons):
			frappe.set_user(user)
			with self.assertRaises(frappe.PermissionError):
				api.record_authority_result(name, "QD-01", "2027-02-01", prices)
		frappe.set_user(self.fin)
		with self.assertRaises(frappe.ValidationError):
			api.record_authority_result(name, "", "2027-02-01", {rows["DV-TEST-A"]: 300000})
		out = api.record_authority_result(name, "QD-01/2027", "2027-02-01", prices)
		frappe.set_user("Administrator")
		self.assertEqual(out, {"workflow_state": pr.AUTHORITY_APPROVED})
		a = self._item(name, "DV-TEST-A")
		self.assertEqual((float(a.proposed_price), float(a.authority_price)), (302100.0, 300000.0))
		doc = frappe.get_doc(DT, name)
		self.assertEqual(doc.authority_doc_no, "QD-01/2027")
		hist = frappe.get_doc("NC Technical Service", "DV-TEST-A").approved_prices
		self.assertEqual(len(hist), 1)
		self.assertEqual(
			(float(hist[0].price), str(hist[0].effective_date), hist[0].authority_doc_no),
			(300000.0, "2027-02-01", "QD-01/2027"),
		)

	def test_TC_PRICE_07_tu_choi_ve_nhap_bao_tai_chinh(self):
		name = self._submitted()
		with self.assertRaises(frappe.ValidationError):
			self._act(self.head, name, "Từ chối")
		with self.assertRaises(frappe.ValidationError):
			self._act(self.head, name, "Từ chối", reason="  ")
		self._act(self.head, name, "Từ chối", reason="Giá cao hơn mặt bằng của khoa")
		self.assertEqual(self._state(name), pr.DRAFT)
		doc = frappe.get_doc(DT, name)
		self.assertEqual(doc.department_confirmations, [])
		logs = self._logs(self.fin, name)
		self.assertTrue(any("Giá cao hơn mặt bằng của khoa" in s and "trưởng khoa" in s for s in logs))
		# lại gửi được; Giám đốc từ chối ở cấp phê duyệt cũng về Nháp, bỏ xác nhận dòng
		self._act(self.fin, name, "Gửi duyệt")
		self._act(self.head, name, "Xác nhận")
		self._act(self.dir, name, "Từ chối", reason="Chưa phù hợp")
		self.assertEqual(self._state(name), pr.DRAFT)

	def test_quyen_hanh_dong(self):
		name = self._create(apply_from="2027-01-01")
		for user in (self.dir, self.head, self.aud, self.cons):
			with self.assertRaises(frappe.PermissionError):
				self._act(user, name, "Gửi duyệt")
		self._act(self.fin, name, "Gửi duyệt")
		for user in (self.aud, self.cons, self.fin, self.head3):
			with self.assertRaises(frappe.PermissionError):
				self._act(user, name, "Xác nhận")
		for user in (self.aud, self.cons, self.fin, self.head3):
			with self.assertRaises(frappe.PermissionError):
				self._act(user, name, "Từ chối", reason="x")
		self._act(self.head, name, "Xác nhận")
		for user in (self.aud, self.cons, self.fin, self.head):
			with self.assertRaises(frappe.PermissionError):
				self._act(user, name, "Phê duyệt")
		with self.assertRaises(frappe.ValidationError):  # hành động sai trạng thái
			self._act(self.fin, name, "Gửi duyệt")
		frappe.set_user(self.fin)
		acts = api.get_proposal(name)["actions"]
		frappe.set_user(self.dir)
		dacts = api.get_proposal(name)["actions"]
		frappe.set_user("Administrator")
		self.assertEqual(acts, [])
		self.assertEqual(sorted(dacts), ["Phê duyệt", "Từ chối"])

	def test_FR_PRICE_010_lich_su_chi_them(self):
		name = self._to_director()
		# trùng (dịch vụ, loại giá, ngày): chặn phê duyệt, trạng thái không đổi
		prior = self._create()
		svc = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		svc.flags.price_history_write = True
		svc.append(
			"approved_prices",
			{
				"price_category": "PC-GOLD",
				"price": 1,
				"effective_date": "2027-01-01",
				"price_proposal": prior,
			},
		)
		svc.save(ignore_permissions=True)
		with self.assertRaises(frappe.ValidationError) as cm:
			self._act(self.dir, name, "Phê duyệt")
		self.assertIn("DV-TEST-A", str(cm.exception))
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		self.assertEqual(len(frappe.get_doc("NC Technical Service", "DV-TEST-B").approved_prices), 0)
		# sửa, xóa, thêm tay bị chặn
		svc = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		svc.approved_prices[0].price = 5
		with self.assertRaises(frappe.ValidationError):
			svc.save(ignore_permissions=True)
		svc = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		svc.set("approved_prices", [])
		with self.assertRaises(frappe.ValidationError):
			svc.save(ignore_permissions=True)
		svc = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		svc.append(
			"approved_prices",
			{
				"price_category": "PC-GOLD",
				"price": 2,
				"effective_date": "2030-01-01",
				"price_proposal": prior,
			},
		)
		with self.assertRaises(frappe.ValidationError):
			svc.save(ignore_permissions=True)
		# sửa tên dịch vụ (không đụng lịch sử) vẫn được
		svc = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		svc.service_name = "Tên mới"
		svc.save(ignore_permissions=True)

	def test_FR_NOTI_003_viec_cho(self):
		self._two_departments()
		name = self._submitted()
		got = {
			user: api.pending_for(user) for user in (self.head, self.head2, self.head3, self.dir, self.fin)
		}
		self.assertEqual([p["name"] for p in got[self.head]], [name])
		self.assertEqual(got[self.head][0]["state"], pr.WAIT_DEPT)
		self.assertEqual([p["name"] for p in got[self.head2]], [name])
		self.assertEqual(got[self.head3], [])
		self.assertEqual(got[self.dir], [])
		self.assertEqual(got[self.fin], [])
		self._act(self.head, name, "Xác nhận")
		self.assertEqual(api.pending_for(self.head), [])
		self._act(self.head2, name, "Xác nhận")
		self.assertEqual([p["name"] for p in api.pending_for(self.dir)], [name])
		self.assertEqual(api.pending_for(self.head2), [])
		self.assertEqual(api.pending_for(self.aud), [])


class TestComparisonExport(ActionCase):
	"""FR-OUT-007, TC-OUT-05."""

	def setUp(self):
		super().setUp()
		from normcore.tests.benchmark_utils import make_facility, price_values

		for i, (prov, price) in enumerate([("Hà Nội", 250000), ("Hà Nội", 280000), ("Huế", 300000)]):
			make_facility(f"BV-N84-{i}", province=prov)
			doc = frappe.get_doc(
				price_values(
					facility=f"BV-N84-{i}",
					price=price,
					price_category="PC-GOLD",
					technical_service="DV-TEST-A",
					service_name_raw="Dịch vụ thử",
					effective_date="2026-06-01",
					source_doc_no=f"QD-{i}",
				)
			)
			doc.insert(ignore_permissions=True)

	def _events(self, ref):
		return frappe.get_all(
			"NC Audit Event", {"event_type": "Xuất tệp", "ref_name": ref}, ["user", "ref_doctype", "detail"]
		)

	def _file(self, fn, user, *args, **kw):
		from normcore.api import export as export_api

		frappe.set_user(user)
		frappe.response.pop("filecontent", None)
		try:
			fn(*args, **kw)
		finally:
			frappe.set_user("Administrator")
		return frappe.response["filename"], frappe.response["filecontent"]

	def test_TC_OUT_05_xuat_bang_so_sanh_gia(self):
		import io

		from openpyxl import load_workbook

		from normcore.api import export as export_api
		from normcore.exports import meta as meta_mod

		# từ lần tính đã khóa (hộp thoại SCR-DSK-028)
		before = len(self._events(self.run.name))
		name, content = self._file(export_api.export_file, self.fin, "price_comparison", run=self.run.name)
		self.assertEqual(name, f"so-sanh-gia-{self.run.name}.xlsx")
		wb = load_workbook(io.BytesIO(content))
		ws = wb["Tổng hợp"]
		header = [c.value for c in ws[1]]
		self.assertNotIn("Giá đề xuất", header)
		rows = {r[0].value: [c.value for c in r] for r in ws.iter_rows(min_row=2)}
		a = rows["DV-TEST-A"]
		self.assertEqual(a[header.index("Số đơn vị")], 3)
		self.assertEqual(a[header.index("Thấp nhất")], 250000)
		self.assertEqual(a[header.index("Trung vị")], 280000)
		self.assertEqual(a[header.index("Cao nhất")], 300000)
		self.assertEqual(a[header.index("Giá làm tròn")], 302100)
		self.assertIsNotNone(a[header.index("Độ lệch (%)")])
		b = rows["DV-TEST-B"]
		self.assertEqual(b[header.index("Ghi chú")], "Chưa đủ dữ liệu so sánh")
		wp = wb["Giá tham chiếu"]
		ph = [c.value for c in wp[1]]
		prices = [[c.value for c in r] for r in wp.iter_rows(min_row=2)]
		self.assertEqual(len(prices), 3)
		self.assertEqual(sorted(p[ph.index("Giá")] for p in prices), [250000, 280000, 300000])
		self.assertTrue(
			all(
				p[ph.index("Ngày hiệu lực")] and p[ph.index("Nguồn")] and p[ph.index("Đơn vị tham chiếu")]
				for p in prices
			)
		)
		info = {r[0].value: r[1].value for r in wb[meta_mod.INFO_SHEET].iter_rows()}
		self.assertEqual(info["Mã lần tính giá"], self.run.name)
		ev = self._events(self.run.name)
		self.assertEqual(len(ev), before + 1)
		self.assertIn("Bảng so sánh giá", ev[-1]["detail"])

		# từ phương án giá: có cột giá đề xuất; Trưởng khoa chỉ dòng của khoa mình
		self._two_departments()
		prop = self._create(apply_from="2027-01-01")
		doc = frappe.get_doc(DT, prop)
		doc.items[0].proposed_price = 295000
		frappe.set_user(self.fin)
		doc.save()
		frappe.set_user("Administrator")
		name, content = self._file(api.export_price_comparison, self.fin, prop)
		self.assertEqual(name, f"so-sanh-gia-{prop}.xlsx")
		wb = load_workbook(io.BytesIO(content))
		ws = wb["Tổng hợp"]
		header = [c.value for c in ws[1]]
		rows = {r[0].value: [c.value for c in r] for r in ws.iter_rows(min_row=2)}
		self.assertEqual(rows["DV-TEST-A"][header.index("Giá đề xuất")], 295000)
		self.assertEqual(set(rows), {"DV-TEST-A", "DV-TEST-B"})
		self.assertEqual(len(self._events(prop)), 1)
		_n, content = self._file(api.export_price_comparison, self.head2, prop)
		rows = [r[0].value for r in load_workbook(io.BytesIO(content))["Tổng hợp"].iter_rows(min_row=2)]
		self.assertEqual(rows, ["DV-TEST-B"])
		# không quyền: Clinician; Auditor đọc được
		clin = make_user("clin2.n84@normcore.test", "NC Clinician")
		with self.assertRaises(frappe.PermissionError):
			self._file(api.export_price_comparison, clin, prop)
		with self.assertRaises(frappe.PermissionError):
			self._file(export_api.export_file, clin, "price_comparison", run=self.run.name)
		self._file(api.export_price_comparison, self.aud, prop)


class TestYC06ComparisonCpi(TestComparisonExport):
	"""NORM-94 YC-06: tệp so sánh có sheet "Hiệu chỉnh CPI" (FR-OUT-007)."""

	test_TC_OUT_05_xuat_bang_so_sanh_gia = None  # đã chạy ở lớp cha; không chạy lại

	def _wb(self):
		import io

		from openpyxl import load_workbook

		from normcore.api import export as export_api

		_n, content = self._file(export_api.export_file, self.fin, "price_comparison", run=self.run.name)
		return load_workbook(io.BytesIO(content))

	def test_YC06_tep_so_sanh_co_sheet_cpi(self):
		for month, value in (("2026-06-01", 100), ("2026-12-01", 104)):
			frappe.get_doc({"doctype": "NC CPI Index", "month": month, "index_value": value}).insert(
				ignore_permissions=True
			)
		wb = self._wb()
		self.assertIn("Hiệu chỉnh CPI", wb.sheetnames)
		self.assertEqual(wb.sheetnames[:2], ["Tổng hợp", "Giá tham chiếu"])
		ws = wb["Hiệu chỉnh CPI"]
		self.assertEqual(ws["A1"].value, "Chỉ số giá tháng 12/2026: 104")
		header = [c.value for c in ws[2]]
		row = next([c.value for c in r] for r in ws.iter_rows(min_row=3) if r[0].value == "DV-TEST-A")
		self.assertEqual(row[header.index("Trung vị giá gốc")], 280000)
		self.assertEqual(row[header.index("Trung vị giá hiệu chỉnh")], 291200)
		# sheet cũ giữ giá gốc
		summary = wb["Tổng hợp"]
		h = [c.value for c in summary[1]]
		a = next([c.value for c in r] for r in summary.iter_rows(min_row=2) if r[0].value == "DV-TEST-A")
		self.assertEqual(a[h.index("Trung vị")], 280000)

	def test_YC06_tep_so_sanh_khong_co_chi_so(self):
		ws = self._wb()["Hiệu chỉnh CPI"]
		self.assertEqual(ws["A1"].value, "Chưa có chỉ số giá của tháng tính giá; dùng giá gốc")
		self.assertEqual(ws.max_row, 1)

	def test_NORM97_tep_so_sanh_thieu_chi_so_co_canh_bao(self):
		wb = self._wb()
		ws = wb["Hiệu chỉnh CPI"]
		self.assertEqual(ws["A1"].value, "Chưa có chỉ số giá của tháng tính giá; dùng giá gốc")
		self.assertIn("thiếu chỉ số giá tháng 12/2026", ws["B1"].value)
		info = {r[0].value: r[1].value for r in wb["Thông tin xuất"].iter_rows() if r[0].value}
		self.assertEqual(info["Hiệu chỉnh CPI"], ws["B1"].value)

	def test_NORM97_tep_so_sanh_co_chi_so_ghi_nhan_hieu_chinh(self):
		for month, value in (("2026-06-01", 100), ("2026-12-01", 104)):
			frappe.get_doc({"doctype": "NC CPI Index", "month": month, "index_value": value}).insert(
				ignore_permissions=True
			)
		wb = self._wb()
		info = {r[0].value: r[1].value for r in wb["Thông tin xuất"].iter_rows() if r[0].value}
		self.assertTrue(info["Hiệu chỉnh CPI"].startswith("Đã hiệu chỉnh CPI tháng 12/2026 (chỉ số 104)"))


class TestYC07Acknowledged(ActionCase):
	"""NORM-94 YC-07: acknowledged_rows (tên dòng hoặc mã dịch vụ); thông báo nêu tên dịch vụ."""

	def _below(self):
		return self._to_director(edit={"DV-TEST-A": (280000, "Giá cạnh tranh theo vùng")})

	def test_YC07_thieu_dong_thong_bao_nen_ten_dich_vu(self):
		name = self._below()
		with self.assertRaises(frappe.ValidationError) as cm:
			self._act(self.dir, name, "Phê duyệt", acknowledged_rows=[])
		msg = str(cm.exception)
		svc_name = frappe.db.get_value("NC Technical Service", "DV-TEST-A", "service_name")
		self.assertIn(f"DV-TEST-A · {svc_name}", msg)
		self.assertIn("280.000", msg)
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)

	def test_YC07_acknowledged_rows_theo_ten_dong(self):
		name = self._below()
		self._act(self.dir, name, "Phê duyệt", acknowledged_rows=[self._item(name, "DV-TEST-A").name])
		self.assertEqual(self._state(name), pr.APPROVED)
		self.assertEqual(self._item(name, "DV-TEST-A").director_ack, 1)

	def test_YC07_acknowledged_rows_theo_ma_dich_vu_dang_json(self):
		name = self._below()
		self._act(self.dir, name, "Phê duyệt", acknowledged_rows='["DV-TEST-A"]')
		self.assertEqual(self._state(name), pr.APPROVED)

	def test_YC07_hai_tham_so_hop_lai_va_khong_nhan_nham_dong(self):
		name = self._below()
		with self.assertRaises(frappe.ValidationError):
			self._act(self.dir, name, "Phê duyệt", acknowledged_rows=["DV-TEST-B"])
		self._act(
			self.dir,
			name,
			"Phê duyệt",
			acknowledged=[],
			acknowledged_rows=["DV-TEST-A"],
		)
		self.assertEqual(self._state(name), pr.APPROVED)


class TestYC10Notifications(ActionCase):
	"""NORM-94 YC-10: thông báo của bước trước tự đóng khi phương án giá chuyển trạng thái."""

	def _unread(self, user, name, text):
		return frappe.get_all(
			"Notification Log",
			{"for_user": user, "document_name": name, "read": 0, "subject": ["like", f"%{text}%"]},
		)

	def test_YC10_phuong_an_gia_thong_bao_tu_dong(self):
		name = self._submitted()
		self.assertTrue(self._unread(self.head, name, "chờ khoa xác nhận"))
		self._act(self.head, name, "Xác nhận")
		self.assertFalse(self._unread(self.head, name, "chờ khoa xác nhận"))
		self.assertTrue(self._unread(self.dir, name, "chờ phê duyệt"))
		self._act(self.dir, name, "Phê duyệt")
		self.assertFalse(self._unread(self.dir, name, "chờ phê duyệt"))
		self.assertTrue(
			self._unread(self.fin, name, "đã duyệt")
			or frappe.get_all("Notification Log", {"document_name": name, "read": 0})
		)


class TestNORM101PartialConfirm(ActionCase):
	"""NORM-101: xác nhận một phần chỉ đóng thông báo của trưởng khoa vừa xác nhận (TC-NOTI-01)."""

	def _unread(self, user, name, text):
		return frappe.get_all(
			"Notification Log",
			{"for_user": user, "document_name": name, "read": 0, "subject": ["like", f"%{text}%"]},
		)

	def test_TC_NOTI_01_xac_nhan_mot_phan_khong_dong_khoa_khac(self):
		self._two_departments()
		name = self._submitted()
		self.assertTrue(self._unread(self.head, name, "chờ khoa xác nhận"))
		self.assertTrue(self._unread(self.head2, name, "chờ khoa xác nhận"))
		self._act(self.head, name, "Xác nhận")
		self.assertEqual(self._state(name), pr.WAIT_DEPT)
		self.assertFalse(self._unread(self.head, name, "chờ khoa xác nhận"))
		self.assertTrue(self._unread(self.head2, name, "chờ khoa xác nhận"))
		self._act(self.head2, name, "Xác nhận")
		self.assertFalse(self._unread(self.head2, name, "chờ khoa xác nhận"))
		self.assertTrue(self._unread(self.dir, name, "chờ phê duyệt"))
		logs = frappe.get_all("Notification Log", {"document_name": name}, ["document_type", "document_name"])
		self.assertTrue(logs)
		for log in logs:
			self.assertEqual((log.document_type, log.document_name), (DT, name))


class TestDirectSaveBypass(ActionCase):
	"""QA rework: save trực tiếp ở "Nháp" không được né FR-PRICE-002/003/004."""

	def _direct(self, name, mutate):
		doc = frappe.get_doc(DT, name)
		mutate(doc)
		frappe.set_user(self.fin)
		try:
			doc.save()
		finally:
			frappe.set_user("Administrator")

	def test_TC_PRICE_02_khong_ne_can_cu_bang_cach_sua_gia_lam_tron(self):
		name = self._create(apply_from="2027-01-01")

		def evade(doc):
			row = next(i for i in doc.items if i.technical_service == "DV-TEST-A")
			row.proposed_price = 295000
			row.rounded_price = 295000  # định né FR-PRICE-002

		with self.assertRaises(frappe.ValidationError):
			self._direct(name, evade)
		row = self._item(name, "DV-TEST-A")
		self.assertEqual(float(row.rounded_price), 302100.0)
		self.assertEqual(float(row.proposed_price), 302100.0)

	def test_TC_PRICE_03_khong_ne_xac_nhan_bang_cach_ha_gia_thanh(self):
		name = self._create(apply_from="2027-01-01")

		def evade(doc):
			row = next(i for i in doc.items if i.technical_service == "DV-TEST-A")
			row.proposed_price = 280000
			row.adjustment_basis = "x"
			row.full_cost = 1  # định né FR-PRICE-003

		with self.assertRaises(frappe.ValidationError):
			self._direct(name, evade)
		self.assertEqual(self._item(name, "DV-TEST-A").below_cost, 0)
		self.assertAlmostEqual(float(self._item(name, "DV-TEST-A").full_cost), 287745.46, places=2)

	def test_TC_PRICE_04_khong_doi_khoa_xac_nhan_bang_save(self):
		self._two_departments()
		name = self._create(apply_from="2027-01-01")
		with self.assertRaises(frappe.ValidationError):
			self._direct(
				name,
				lambda d: setattr(
					next(i for i in d.items if i.technical_service == "DV-TEST-B"), "department", self.dept
				),
			)
		self.assertEqual(self._item(name, "DV-TEST-B").department, "KHOA-TEST-2")


class TestScenarioSource(ActionCase):
	"""FR-PRICE-001: nguồn là kịch bản điều chỉnh của FEAT-029 (ASM-030-01, 19)."""

	def _suggest(self, rule, target, current, suggested, component):
		cost = frappe.db.get_value(
			"NC Service Cost", {"costing_run": self.run.name, "technical_service": "DV-TEST-A"}
		)
		doc = frappe.get_doc(
			{
				"doctype": "NC Adjustment Suggestion",
				"service_cost": cost,
				"rule_code": rule,
				"direction": "Giảm",
				"component": component,
				"target_ref": target,
				"current_value": current,
				"suggested_value": suggested,
			}
		)
		doc.flags.adj_system = True
		return doc.insert(ignore_permissions=True).name

	def _accept(self, adj):
		from normcore.api import scenario

		frappe.set_user(self.fin)
		try:
			return scenario.accept_suggestion(adj)
		finally:
			frappe.set_user("Administrator")

	def _scenario(self):
		out = self._accept(self._suggest("BR-ADJ-001", "EQ1", "0,5", "0,4", "EQUIPMENT"))
		self.assertEqual(out["outcome"], "scenario")
		return out["scenario"]

	def test_FR_PRICE_001_lap_tu_kich_ban(self):
		scenario = self._scenario()
		self.assertEqual(frappe.db.get_value("NC Costing Run", scenario, "status"), "Đã tính")
		name = self._create(costing_run=scenario)
		doc = frappe.get_doc(DT, name)
		self.assertEqual(doc.costing_run, scenario)
		costs = {
			c.technical_service: c
			for c in frappe.get_all(
				"NC Service Cost",
				{"costing_run": scenario},
				["technical_service", "rounded_price", "full_cost"],
			)
		}
		self.assertEqual(len(doc.items), len(costs))
		self.assertEqual(len(doc.items), 2)
		for i in doc.items:  # giá đề xuất đọc từ CSDL của kịch bản, không đặt số mới
			self.assertEqual(float(i.proposed_price), float(costs[i.technical_service].rounded_price))
			self.assertEqual(float(i.full_cost), float(costs[i.technical_service].full_cost))
		# giá kịch bản khác giá lần gốc đã khóa
		origin = frappe.db.get_value(
			"NC Service Cost",
			{"costing_run": self.run.name, "technical_service": "DV-TEST-A"},
			"rounded_price",
		)
		self.assertNotEqual(float(self._item(name, "DV-TEST-A").proposed_price), float(origin))
		frappe.set_user(self.fin)
		data = api.get_proposal(name)
		frappe.set_user("Administrator")
		self.assertEqual(data["source"], {"run": scenario, "based_on_run": self.run.name})

	def test_FR_PRICE_001_kich_ban_tren_lan_chua_khoa_bi_tu_choi(self):
		scenario = self._scenario()
		frappe.db.set_value("NC Costing Run", self.run.name, "status", "Đã tính")
		frappe.set_user(self.fin)
		with self.assertRaises(frappe.ValidationError) as cm:
			api.create_proposal(scenario)
		self.assertIn("kịch bản của lần tính giá đã khóa", str(cm.exception))

	def test_FR_PRICE_001_kich_ban_chua_tinh_xong_bi_tu_choi(self):
		scenario = self._scenario()
		frappe.db.set_value("NC Costing Run", scenario, "status", "Nháp")
		frappe.set_user(self.fin)
		with self.assertRaises(frappe.ValidationError):
			api.create_proposal(scenario)

	def test_FR_PRICE_001_kich_ban_doi_sau_khi_lap_chan_gui_duyet(self):
		scenario = self._scenario()
		name = self._create(costing_run=scenario, apply_from="2027-01-01")
		# chấp nhận thêm gợi ý vào kịch bản sau khi lập phương án
		out = self._accept(self._suggest("BR-ADJ-005", self.params.name, "5%", "4%", "PARAMETER"))
		self.assertEqual(out["scenario"], scenario)
		with self.assertRaises(frappe.ValidationError) as cm:
			self._act(self.fin, name, "Gửi duyệt")
		self.assertIn(scenario, str(cm.exception))
		self.assertIn("lập phương án mới", str(cm.exception))
		self.assertEqual(self._state(name), pr.DRAFT)

	def test_FR_PRICE_001_kich_ban_doi_sau_gui_duyet_chan_phe_duyet(self):
		scenario = self._scenario()
		name = self._create(costing_run=scenario, apply_from="2027-01-01")
		self._act(self.fin, name, "Gửi duyệt")
		self._act(self.head, name, "Xác nhận")
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		self._accept(self._suggest("BR-ADJ-005", self.params.name, "5%", "4%", "PARAMETER"))
		with self.assertRaises(frappe.ValidationError) as cm:
			self._act(self.dir, name, "Phê duyệt")
		self.assertIn("lập phương án mới", str(cm.exception))
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		self.assertEqual(len(frappe.get_doc("NC Technical Service", "DV-TEST-A").approved_prices), 0)

	def test_nguon_lan_khoa_khong_doi_van_gui_duoc(self):
		name = self._create(apply_from="2027-01-01")
		self.assertEqual(self._act(self.fin, name, "Gửi duyệt"), {"workflow_state": pr.WAIT_DEPT})


class TestYC02UserPermission(ActionCase):
	"""NORM-94 YC-02: trưởng khoa có User Permission NC Department (áp mọi DocType, như tạo tay trên Desk)
	vẫn mở và xác nhận được phương án nhiều khoa; bảng con không bị chặn bởi User Permission của Frappe."""

	def test_TC_PRICE_04_truong_khoa_user_permission_nhieu_khoa(self):
		self._two_departments()
		for user, dept in ((self.head, self.dept), (self.head2, "KHOA-TEST-2")):
			self._grant_all(user, dept)
		name = self._submitted()
		self.assertEqual(self._state(name), pr.WAIT_DEPT)
		for user in (self.head, self.head2):
			frappe.set_user(user)
			try:
				self.assertTrue(frappe.has_permission(DT, "read", doc=name))
				frappe.get_doc(DT, name)  # kiểm User Permission trên Link của bảng con xảy ra ở đây
				data = api.get_proposal(name)
				self.assertEqual(len(data["items"]), 2)
			finally:
				frappe.set_user("Administrator")
		self._act(self.head, name, "Xác nhận")
		self.assertEqual(self._state(name), pr.WAIT_DEPT)
		with self.assertRaises(frappe.PermissionError):
			self._act(self.head, name, "Xác nhận")
		self._act(self.head2, name, "Xác nhận")
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		self.assertTrue(any("chờ phê duyệt" in s for s in self._logs(self.dir, name)))

	def test_YC02_quyen_vai_tro_khac(self):
		self._two_departments()
		self._grant_all(self.head, self.dept)
		self._grant_all(self.head3, "KHOA-N84-Y")
		name = self._submitted()
		clin = make_user("clin2.n94@normcore.test", "NC Clinician")
		frappe.set_user(clin)
		with self.assertRaises(frappe.PermissionError):
			api.get_proposal(name)
		frappe.set_user(self.aud)
		self.assertTrue(api.get_proposal(name)["items"])
		frappe.set_user("Administrator")
		for action in ("Xác nhận", "Từ chối"):
			with self.assertRaises(frappe.PermissionError):
				self._act(self.aud, name, action, reason="x")
		frappe.set_user(self.fin)
		self.assertTrue(api.get_proposal(name)["items"])
		frappe.set_user(self.head3)  # khoa không có dòng nào
		self.assertFalse(frappe.has_permission(DT, "read", doc=name))
		frappe.set_user("Administrator")

	def test_YC02_cha_van_hep_theo_khoa(self):
		"""Không nới phạm vi khoa của DocType cha: trưởng khoa không đọc NC Norm Set của khoa khác."""
		self._grant_all(self.head3, "KHOA-N84-Y")
		for field in ("department",):
			for dt in ("NC Norm Set", "NC Clinical Procedure", "NC Equipment"):
				meta = frappe.get_meta(dt)
				df = meta.get_field(field)
				self.assertTrue(df is None or not df.ignore_user_permissions, dt)


N96_NGOAI, N96_XN, N96_CDHA = "KHOA-N96-NGOAI", "KHOA-N96-XN", "KHOA-N96-CDHA"


class TestNORM96DeptConfirmation(ActionCase):
	"""NORM-96: ba trưởng khoa (mô phỏng tk.ngoai, tk.xn, tk.cdha, phiếu PAG-2026-107) xác nhận bằng người dùng thật."""

	def setUp(self):
		super().setUp()
		from normcore.tests.utils import make_base

		for svc, dept in (("DV-N96-N", N96_NGOAI), ("DV-N96-X", N96_XN), ("DV-N96-C", N96_CDHA)):
			make_base(svc, dept)
		self.u = {
			N96_NGOAI: make_user("tk.ngoai.n96@normcore.test", "NC Department Head"),
			N96_XN: make_user("tk.xn.n96@normcore.test", "NC Department Head"),
			N96_CDHA: make_user("tk.cdha.n96@normcore.test", "NC Department Head"),
		}
		self.bs = make_user("bs.ngoai.n96@normcore.test", "NC Clinician")
		self.ktv = make_user("ktv.xn.n96@normcore.test", "NC Clinician")
		for dept, user in self.u.items():
			self._grant_all(user, dept)
			frappe.db.set_value("NC Department", dept, "head_user", user)
		self._grant_all(self.bs, N96_NGOAI)
		self._grant_all(self.ktv, N96_XN)
		self._three_departments()

	def _three_departments(self):
		cost = lambda svc: frappe.db.get_value(  # noqa: E731
			"NC Service Cost", {"costing_run": self.run.name, "technical_service": svc}
		)
		frappe.db.set_value("NC Service Cost", cost("DV-TEST-A"), "department", N96_NGOAI)
		frappe.db.set_value("NC Service Cost", cost("DV-TEST-B"), "department", N96_XN)
		third = frappe.copy_doc(frappe.get_doc("NC Service Cost", cost("DV-TEST-B")))
		third.technical_service, third.department = "DV-N96-C", N96_CDHA
		third.flags.ignore_permissions = True
		third.insert()

	def _submitted3(self):
		name = self._submitted()
		self.assertEqual(self._state(name), pr.WAIT_DEPT)
		return name

	def _confirmations(self, name):
		return {r.department: r for r in frappe.get_doc(DT, name).department_confirmations}

	def _as(self, user, fn):
		frappe.set_user(user)
		try:
			return fn()
		finally:
			frappe.set_user("Administrator")

	def _counts(self, name):
		return (
			frappe.db.count("Version", {"ref_doctype": DT, "docname": name}),
			frappe.db.count("Notification Log", {"document_type": DT, "document_name": name}),
		)

	def test_TC_PRICE_04_khoi_tao_ba_khoa(self):
		name = self._submitted3()
		self.assertEqual(set(self._confirmations(name)), {N96_NGOAI, N96_XN, N96_CDHA})

	def test_TC_PRICE_04_ba_truong_khoa_xac_nhan_khoa_minh(self):
		name = self._submitted3()
		order = (N96_NGOAI, N96_XN, N96_CDHA)
		for i, dept in enumerate(order):
			user = self.u[dept]
			self.assertTrue(self._as(user, lambda: frappe.has_permission(DT, "read", doc=name)))
			self._as(user, lambda: frappe.get_doc(DT, name).check_permission("read"))
			data = self._as(user, lambda: api.get_proposal(name))
			self.assertEqual(len(data["items"]), 3)
			self.assertEqual(data["my_departments"], [dept])
			self.assertIn("Xác nhận", data["actions"])
			before = frappe.utils.now_datetime()
			self._act(user, name, "Xác nhận", department=dept, note="Đồng ý")
			after = frappe.utils.now_datetime()
			row = self._confirmations(name)[dept]
			self.assertEqual(row.confirmed_by, user)
			self.assertEqual(row.note, "Đồng ý")
			self.assertTrue(row.confirmed_on)
			self.assertTrue(
				before.replace(microsecond=0) <= frappe.utils.get_datetime(row.confirmed_on) <= after
			)
			waiting = [d for d in order[i + 1 :]]
			for d in waiting:
				self.assertFalse(self._confirmations(name)[d].confirmed_by)
			if waiting:
				self.assertEqual(self._state(name), pr.WAIT_DEPT)
				self.assertEqual([s for s in self._logs(self.dir, name) if "chờ phê duyệt" in s], [])
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		self.assertEqual({r.confirmed_by for r in self._confirmations(name).values()}, set(self.u.values()))
		self.assertEqual(len([s for s in self._logs(self.dir, name) if "chờ phê duyệt" in s]), 1)
		for user in self.u.values():
			unread = frappe.get_all(
				"Notification Log",
				{
					"for_user": user,
					"document_name": name,
					"read": 0,
					"subject": ["like", "%chờ khoa xác nhận%"],
				},
			)
			self.assertEqual(unread, [])

	def test_TC_PRICE_04_tu_choi_xac_nhan_khoa_khac(self):
		name = self._submitted3()
		before = self._counts(name)
		attempts = (
			(self.u[N96_NGOAI], N96_XN),
			(self.u[N96_XN], N96_CDHA),
			(self.u[N96_CDHA], N96_NGOAI),
			(self.head3, N96_NGOAI),
			(self.head3, None),
		)
		for user, dept in attempts:
			with self.assertRaises(frappe.PermissionError):
				self._act(user, name, "Xác nhận", department=dept)
		for row in self._confirmations(name).values():
			self.assertFalse(row.confirmed_by)
			self.assertFalse(row.confirmed_on)
		self.assertEqual(self._state(name), pr.WAIT_DEPT)
		self.assertEqual(self._counts(name), before)
		self.assertFalse(self._as(self.head3, lambda: frappe.has_permission(DT, "read", doc=name)))

	def test_TC_PRICE_04_khong_xac_nhan_lai_hay_ghi_de(self):
		name = self._submitted3()
		self._act(self.u[N96_NGOAI], name, "Xác nhận", department=N96_NGOAI)
		first = self._confirmations(name)[N96_NGOAI]
		by, on = first.confirmed_by, first.confirmed_on
		for user in (self.u[N96_XN], self.u[N96_NGOAI]):
			with self.assertRaises(frappe.PermissionError):
				self._act(user, name, "Xác nhận", department=N96_NGOAI)
		again = self._confirmations(name)[N96_NGOAI]
		self.assertEqual((again.confirmed_by, again.confirmed_on), (by, on))

	def test_NORM96_vai_tro_khac_khong_xac_nhan(self):
		name = self._submitted3()
		for user in (self.bs, self.ktv):
			self.assertFalse(self._as(user, lambda: frappe.has_permission(DT, "read", doc=name)))
			with self.assertRaises(frappe.PermissionError):
				self._as(user, lambda: frappe.get_doc(DT, name).check_permission("read"))
			with self.assertRaises(frappe.PermissionError):
				self._as(user, lambda: api.get_proposal(name))
			with self.assertRaises(
				frappe.PermissionError
			):  # không có quyền đọc DocType nên không liệt kê được
				self._as(user, lambda: frappe.get_list(DT, pluck="name"))
		self.assertEqual(len(self._as(self.aud, lambda: api.get_proposal(name))["items"]), 3)
		for dept in (None, N96_NGOAI):
			with self.assertRaises(frappe.PermissionError):
				self._act(self.aud, name, "Xác nhận", department=dept)
		with self.assertRaises(frappe.PermissionError):
			self._act(self.aud, name, "Từ chối", reason="x")

		def save_as_auditor():
			doc = frappe.get_doc(DT, name)
			doc.title = "Sửa trái phép"
			doc.save()

		with self.assertRaises(frappe.PermissionError):
			self._as(self.aud, save_as_auditor)
		self.assertEqual(len(self._as(self.fin, lambda: api.get_proposal(name))["items"]), 3)
		self.assertTrue(self._as(self.fin, lambda: frappe.has_permission(DT, "write", doc=name)))
		with self.assertRaises(frappe.PermissionError):
			self._act(self.fin, name, "Xác nhận", department=N96_NGOAI)
		with self.assertRaises(frappe.PermissionError):
			self._act(self.dir, name, "Xác nhận", department=N96_NGOAI)
		for row in self._confirmations(name).values():
			self.assertFalse(row.confirmed_by)

	def test_NORM96_danh_sach_theo_khoa(self):
		name = self._submitted3()
		listing = lambda user: set(self._as(user, lambda: frappe.get_list(DT, pluck="name")))  # noqa: E731
		for dept in (N96_NGOAI, N96_XN, N96_CDHA):
			self.assertEqual(listing(self.u[dept]), {name})
		self.assertEqual(listing(self.head3), set())

	def test_TC_CLS_44_pham_vi_khoa_doctype_khac_khong_noi(self):
		from normcore.tests.utils import make_procedure, publish_procedure

		user = self.u[N96_NGOAI]
		procs = {d: make_procedure(svc, d) for d, svc in ((N96_NGOAI, "DV-N96-N"), (N96_XN, "DV-N96-X"))}
		for proc in procs.values():
			publish_procedure(proc, "QĐ-N96", "2026-01-01")
		norm_sets = {}
		for dept, svc in ((N96_NGOAI, "DV-N96-N"), (N96_XN, "DV-N96-X")):
			ns = frappe.get_doc(
				{
					"doctype": "NC Norm Set",
					"technical_service": svc,
					"department": dept,
					"procedure": procs[dept].name,
					"version_no": 1,
				}
			)
			ns.insert(ignore_permissions=True)
			norm_sets[dept] = ns
		for dt, docs in (("NC Norm Set", norm_sets), ("NC Clinical Procedure", procs)):
			own, other = docs[N96_NGOAI], docs[N96_XN]
			self.assertTrue(self._as(user, lambda: frappe.has_permission(dt, "read", doc=own.name)))
			self.assertFalse(self._as(user, lambda: frappe.has_permission(dt, "read", doc=other.name)))
			self.assertFalse(self._as(user, lambda: frappe.has_permission(dt, "write", doc=other.name)))
			listed = set(self._as(user, lambda: frappe.get_list(dt, pluck="name")))
			self.assertIn(own.name, listed)
			self.assertNotIn(other.name, listed)


class TestNORM105YC07(ActionCase):
	"""NORM-105 YC-07: phiếu có hai dòng dưới giá thành (như PAG-2026-105), xác nhận qua apply_action."""

	def _edit(self):
		return {
			"DV-TEST-A": (280000, "Giá cạnh tranh theo vùng"),
			"DV-TEST-B": (1000, "Giá cạnh tranh theo vùng"),
		}

	def _below2(self):
		return self._to_director(edit=self._edit())

	def test_YC07_hai_dong_duoi_gia_thanh_xac_nhan_thieu(self):
		name = self._below2()
		with self.assertRaises(frappe.ValidationError) as cm:
			self._act(self.dir, name, "Phê duyệt", acknowledged_rows=["DV-TEST-A"])
		msg = str(cm.exception)
		svc_b = frappe.db.get_value("NC Technical Service", "DV-TEST-B", "service_name")
		self.assertIn(f"DV-TEST-B · {svc_b}", msg)
		self.assertNotIn("DV-TEST-A", msg)
		self.assertEqual(self._state(name), pr.WAIT_DIRECTOR)
		for row in frappe.get_doc(DT, name).items:
			self.assertEqual(row.director_ack, 0)

	def test_YC07_hai_dong_duoi_gia_thanh_xac_nhan_du(self):
		name = self._below2()
		self._act(
			self.dir,
			name,
			"Phê duyệt",
			acknowledged_rows=[self._item(name, "DV-TEST-A").name, "DV-TEST-B"],
		)
		self.assertEqual(self._state(name), pr.APPROVED)
		for row in frappe.get_doc(DT, name).items:
			expected = 1 if row.technical_service in self._edit() else 0
			self.assertEqual(row.director_ack, expected, row.technical_service)

	def test_YC07_hop_thoai_cung_api(self):
		import json

		name = self._below2()
		acked = [self._item(name, "DV-TEST-A").name, self._item(name, "DV-TEST-B").name]
		self._act(self.dir, name, "Phê duyệt", acknowledged=json.dumps(acked))
		self.assertEqual(self._state(name), pr.APPROVED)
