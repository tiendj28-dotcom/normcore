"""NORM-115: luồng duyệt (G1, G35; sẽ mở rộng ở T04, T05)."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import procedure as proc_api
from normcore.api import procedure_workflow as wf
from normcore.tests.utils import SECTION_FIELDS, fill_sections, make_base, make_procedure, make_user, to_state


class TestNorm115SubmitCheck(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		service, department, _job = make_base()
		self.proc = fill_sections(make_procedure(service, department))

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_get_submit_check_tra_loi_canh_bao_va_nhan_dien(self):
		out = wf.get_submit_check(self.proc.name)
		self.assertEqual(out["errors"], [])
		self.assertEqual(out["identity"]["service"], "DV-TEST-A")
		self.assertEqual(out["identity"]["department_name"], "Khoa thử")
		self.assertEqual(out["warnings"]["empty_sections"], [])

	def test_quy_trinh_moi_bao_loi_du_bay_phan_trong(self):
		"""ASM-NORM115-29 thay ASM-NORM115-03: phần trống là lỗi chặn, không còn là cảnh báo."""
		self.proc.db_set(dict.fromkeys(SECTION_FIELDS), update_modified=False)
		out = wf.get_submit_check(self.proc.name)
		self.assertEqual([e["key"] for e in out["warnings"]["empty_sections"]], list(SECTION_FIELDS))
		self.assertEqual(
			out["errors"],
			[
				f'Phần {title} còn trống; không áp dụng thì ghi "Không có"'
				for title in (
					"Đại cương",
					"Chỉ định",
					"Chống chỉ định",
					"Thận trọng",
					"Chuẩn bị",
					"Theo dõi và xử trí tai biến",
					"Tài liệu tham khảo",
				)
			],
		)

	def test_get_submit_check_khong_co_quyen_doc(self):
		user = make_user("n115.noperm@example.com")
		frappe.set_user(user)
		with self.assertRaises(frappe.PermissionError):
			wf.get_submit_check(self.proc.name)

	def test_G1_G35_dong_y_bi_chan_khi_con_loi(self):
		to_state(self.proc, "Chờ trưởng khoa duyệt")
		frappe.db.delete("NC Procedure Step", {"parent": self.proc.name})
		with self.assertRaises(frappe.ValidationError):
			wf.apply_action(self.proc.name, "Đồng ý")
		self.assertEqual(
			frappe.db.get_value("NC Clinical Procedure", self.proc.name, "workflow_state"),
			"Chờ trưởng khoa duyệt",
		)

	def test_dong_y_van_chay_khi_het_loi(self):
		to_state(self.proc, "Chờ trưởng khoa duyệt")
		wf.apply_action(self.proc.name, "Đồng ý")
		self.assertEqual(
			frappe.db.get_value("NC Clinical Procedure", self.proc.name, "workflow_state"),
			"Chờ hội đồng thẩm định",
		)


class TestNorm115EmptySections(FrappeTestCase):
	"""Mục 2.1 (G1, G35, ASM-NORM115-29): phần bắt buộc còn trống chặn bốn hành động ở máy chủ."""

	STEPS = (
		("Nháp", "Gửi duyệt", {}, "Chờ trưởng khoa duyệt"),
		("Chờ trưởng khoa duyệt", "Đồng ý", {}, "Chờ hội đồng thẩm định"),
		("Chờ hội đồng thẩm định", "Thông qua", {"reason": "Đạt"}, "Chờ ban hành"),
		("Chờ ban hành", "Ban hành", {"decision_no": "1/QĐ", "effective_date": "2026-12-01"}, "Đã ban hành"),
	)

	def setUp(self):
		frappe.set_user("Administrator")
		service, department, _job = make_base()
		self.proc = fill_sections(make_procedure(service, department))
		settings = frappe.get_single("NC Settings")
		settings.council_secretary = "Administrator"
		settings.save(ignore_permissions=True)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _state(self):
		return frappe.db.get_value(wf.DT, self.proc.name, "workflow_state")

	def test_mot_phan_trong_chan_ca_bon_hanh_dong_va_neu_ten_phan(self):
		titles = dict(proc_api.SECTIONS)
		service = frappe.db.get_value("NC Technical Service", self.proc.technical_service, "service_name")
		who = f"{service} ({self.proc.name}):"  # NORM-117 YC-25: câu báo mở đầu bằng tên, mã quy trình
		for state, action, extra, _next in self.STEPS:
			for field in SECTION_FIELDS:
				with self.subTest(action=action, field=field):
					fill_sections(self.proc, **{field: "<p>&nbsp;</p>"})
					to_state(self.proc, state)
					with self.assertRaises(frappe.ValidationError) as cm:
						wf.apply_action(self.proc.name, action, **extra)
					self.assertEqual(
						str(cm.exception),
						f'{who}<br>Phần {titles[field]} còn trống; không áp dụng thì ghi "Không có"',
					)
					self.assertEqual(self._state(), state)

	def test_nhieu_phan_trong_neu_ten_tung_phan(self):
		fill_sections(self.proc, cautions="", references=None)
		with self.assertRaises(frappe.ValidationError) as cm:
			wf.apply_action(self.proc.name, "Gửi duyệt")
		for title in ("Thận trọng", "Tài liệu tham khảo"):
			self.assertIn(f"Phần {title} còn trống", str(cm.exception))
		self.assertNotIn("Phần Đại cương", str(cm.exception))

	def test_ghi_khong_co_thi_qua_ca_bon_hanh_dong(self):
		for state, action, extra, after in self.STEPS:
			self.assertEqual(self._state(), state)
			self.assertEqual(wf.apply_action(self.proc.name, action, **extra)["workflow_state"], after)

	def test_phan_trong_van_tu_choi_duoc(self):
		self.proc.db_set(dict.fromkeys(SECTION_FIELDS), update_modified=False)
		for state in ("Chờ trưởng khoa duyệt", "Chờ hội đồng thẩm định", "Chờ ban hành"):
			with self.subTest(state=state):
				to_state(self.proc, state)
				out = wf.apply_action(self.proc.name, "Từ chối", reason="thiếu nội dung")
				self.assertEqual(out["workflow_state"], "Nháp")

	def test_buoc_khong_nguon_luc_chi_canh_bao(self):
		proc_api.add_step(self.proc.name, "Thực hiện", "Bước không nguồn lực", "Mô tả")
		out = wf.get_submit_check(self.proc.name)
		self.assertEqual(out["errors"], [])
		self.assertEqual([x["step_id"] for x in out["warnings"]["steps_without_resources"]], ["S002"])
		wf.apply_action(self.proc.name, "Gửi duyệt")
		self.assertEqual(self._state(), "Chờ trưởng khoa duyệt")

	def test_mau_xet_nghiem_hien_du_bay_phan_va_goi_dung_ten(self):
		fill_sections(self.proc, qtkt_layout="Xét nghiệm", cautions=None, indications=None)
		shown = proc_api.get_procedure(self.proc.name)["sections"]
		self.assertEqual({s["key"] for s in shown if s["key"] != "steps"}, set(SECTION_FIELDS))
		errors = wf.get_submit_check(self.proc.name)["errors"]
		self.assertEqual([e.split(" còn trống")[0] for e in errors], ["Phần Chỉ định", "Phần An toàn"])


class TestNorm115CouncilAndHistory(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		service, department, _job = make_base()
		self.proc = make_procedure(service, department)
		self.secretary = make_user("n115.sec@example.com", "NC Council Member")
		self.member = make_user("n115.member@example.com", "NC Council Member")
		self.clinician = make_user("n115.clin@example.com", "NC Clinician")
		settings = frappe.get_single("NC Settings")
		settings.council_secretary = self.secretary
		settings.save(ignore_permissions=True)
		to_state(self.proc, "Chờ hội đồng thẩm định")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _item(self):
		return next(i for i in wf.council_queue()["items"] if i["name"] == self.proc.name)

	def test_thanh_vien_khong_phai_thu_ky_thay_hang_cho_khong_co_hanh_dong(self):
		frappe.set_user(self.member)
		out = wf.council_queue()
		self.assertFalse(out["is_secretary"])
		self.assertEqual(self._item()["actions"], [])
		wf.add_review_comment(self.proc.name, "Ý kiến của thành viên")
		self.assertEqual(self._item()["comment_count"], 1)

	def test_thu_ky_co_thong_qua_va_tu_choi(self):
		frappe.set_user(self.secretary)
		self.assertTrue(wf.council_queue()["is_secretary"])
		self.assertEqual(sorted(self._item()["actions"]), sorted(["Thông qua", "Từ chối"]))

	def test_nguoi_chi_giu_clinician_bi_chan(self):
		frappe.set_user(self.clinician)
		with self.assertRaises(frappe.PermissionError):
			wf.council_queue()

	def test_quan_tri_xem_duoc_hang_cho_khong_co_hanh_dong(self):
		"""ASM-NORM115-23: NC Admin xem được hàng chờ, không duyệt thay hội đồng."""
		frappe.set_user(make_user("n115.admin@example.com", "NC Admin"))
		out = wf.council_queue()
		self.assertFalse(out["is_secretary"])
		self.assertEqual(self._item()["actions"], [])
		with self.assertRaises(frappe.PermissionError):
			wf.apply_action(self.proc.name, "Thông qua")

	def test_hai_lan_tu_choi_hai_cap(self):
		to_state(self.proc, "Chờ trưởng khoa duyệt")
		wf.apply_action(self.proc.name, "Từ chối", reason="thiếu bước")
		to_state(self.proc, "Chờ hội đồng thẩm định")
		frappe.set_user(self.secretary)
		wf.apply_action(self.proc.name, "Từ chối", reason="sai liều")
		frappe.set_user("Administrator")
		review = wf.get_review(self.proc.name)
		self.assertEqual([r["level"] for r in review["returns"]], ["trưởng khoa", "hội đồng"])
		self.assertEqual(review["last_return"]["level"], "hội đồng")
		self.assertEqual(review["last_return"]["reason"], "sai liều")
		self.assertEqual(review["secretary"]["user"], self.secretary)
		self.assertEqual(review["identity"]["version_no"], 1)


class TestNorm115SectionsHtml(FrappeTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_L3_sections_html_da_lam_sach(self):
		service, department, _job = make_base()
		proc = make_procedure(service, department)
		proc.overview = "<p>a</p><script>x</script>"
		proc.save(ignore_permissions=True)
		out = proc_api.get_procedure(proc.name)
		self.assertIn("<p>a</p>", out["sections_html"]["overview"])
		self.assertNotIn("<script", out["sections_html"]["overview"])
		self.assertEqual(out["sections_html"]["indications"], "")


class TestNorm115Recall(FrappeTestCase):
	"""G2, AMD-NORM115-03: người soạn rút lại khi trưởng khoa chưa xử lý."""

	def setUp(self):
		from normcore.core import permissions

		frappe.set_user("Administrator")
		service, department, _job = make_base()
		self.author = make_user("n115.author@example.com", "NC Clinician")
		self.other = make_user("n115.other@example.com", "NC Clinician")
		self.head = make_user("n115.head@example.com", "NC Department Head")
		for user in (self.author, self.other, self.head):
			permissions.assign_department(user, department)
		frappe.db.set_value("NC Department", department, "head_user", self.head)
		self.proc = fill_sections(make_procedure(service, department))
		frappe.db.set_value(wf.DT, self.proc.name, "owner", self.author)
		frappe.set_user(self.author)
		wf.apply_action(self.proc.name, "Gửi duyệt")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _state(self):
		return frappe.db.get_value(wf.DT, self.proc.name, "workflow_state")

	def _unread(self, text):
		return frappe.db.count(
			"Notification Log",
			{
				"for_user": self.head,
				"document_name": self.proc.name,
				"read": 0,
				"subject": ["like", f"%{text}%"],
			},
		)

	def test_nguoi_soan_rut_lai_ve_nhap_va_gui_lai_duoc(self):
		self.assertIn("Rút lại", wf.get_review(self.proc.name)["actions"])
		self.assertEqual(self._unread("chờ trưởng khoa"), 1)
		wf.apply_action(self.proc.name, "Rút lại", reason="gửi nhầm")
		self.assertEqual(self._state(), "Nháp")
		self.assertEqual(self._unread("chờ trưởng khoa"), 0)
		self.assertEqual(self._unread("rút lại"), 1)
		review = wf.get_review(self.proc.name)
		self.assertEqual(review["returns"], [])
		self.assertIsNone(review["last_reject"])
		wf.apply_action(self.proc.name, "Gửi duyệt")
		self.assertEqual(self._state(), "Chờ trưởng khoa duyệt")

	def test_nguoi_khac_khong_rut_duoc(self):
		frappe.set_user("Administrator")
		auditor = make_user("n115.aud@example.com", "NC Auditor")
		admin = make_user("n115.adm@example.com", "NC Admin")
		for user in (self.other, self.head, auditor, admin):
			frappe.set_user(user)
			self.assertNotIn("Rút lại", wf.get_review(self.proc.name)["actions"], user)
			with self.assertRaises(frappe.PermissionError):
				wf.apply_action(self.proc.name, "Rút lại")
		self.assertEqual(self._state(), "Chờ trưởng khoa duyệt")

	def test_truong_khoa_da_dong_y_thi_khong_rut_duoc(self):
		frappe.set_user(self.head)
		wf.apply_action(self.proc.name, "Đồng ý")
		frappe.set_user(self.author)
		with self.assertRaises(frappe.ValidationError):
			wf.apply_action(self.proc.name, "Rút lại")
		self.assertEqual(self._state(), "Chờ hội đồng thẩm định")
