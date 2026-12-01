"""NORM-100 T02/T03: Email Account gửi đi mặc định từ site_config và status() (giá trị giả, không SMTP thật)."""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.core import email_setup

CONF = {
	"mail_server": "smtp.example.vn",
	"mail_login": "gui@example.vn",
	"mail_password": "gia-lap-123",
	"use_tls": 1,
	"email_sender_name": "NormCore",
}


class TestEmailSetup(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		for n in frappe.get_all("Email Account", {"default_outgoing": 1}, pluck="name"):
			frappe.db.set_value("Email Account", n, "default_outgoing", 0)
		email_setup.clear_outgoing_cache()

	def tearDown(self):
		frappe.db.rollback()
		email_setup.clear_outgoing_cache()

	def _run(self, conf):
		with patch.object(frappe, "conf", frappe._dict(conf)):
			return email_setup.ensure_outgoing_account()

	def test_NORM100_tao_cap_nhat_khong_doi(self):
		self.assertEqual(self._run(CONF), "created")
		doc = frappe.get_doc("Email Account", "NormCore")
		self.assertEqual((doc.default_outgoing, doc.enable_outgoing, int(doc.smtp_port)), (1, 1, 587))
		self.assertEqual(doc.get_password("password"), "gia-lap-123")
		self.assertNotIn("gia-lap-123", str(doc.as_dict()))
		self.assertEqual(self._run(CONF), "unchanged")
		self.assertEqual(self._run({**CONF, "mail_port": 2525}), "updated")
		self.assertEqual(int(frappe.db.get_value("Email Account", "NormCore", "smtp_port")), 2525)
		# xóa mật khẩu khỏi site_config không làm mất mật khẩu đã lưu (ASM-NORM100-03)
		self.assertEqual(
			self._run({k: v for k, v in CONF.items() if k != "mail_password"} | {"mail_port": 2525}),
			"unchanged",
		)
		self.assertEqual(frappe.get_doc("Email Account", "NormCore").get_password("password"), "gia-lap-123")

	def test_NORM100_bo_qua_va_giu_tai_khoan_khac(self):
		self.assertEqual(self._run({}), "skipped")
		other = frappe.get_doc(
			{
				"doctype": "Email Account",
				"email_account_name": "Khac",
				"email_id": "khac@example.vn",
				"smtp_server": "smtp.khac.vn",
				"enable_outgoing": 1,
				"default_outgoing": 1,
				"no_smtp_authentication": 1,
			}
		).insert(ignore_permissions=True)
		before = frappe.db.count("Email Account")
		self.assertEqual(self._run(CONF), "kept")
		self.assertEqual(frappe.db.count("Email Account"), before)
		self.assertTrue(other.name)

	def test_NORM100_loi_luu_khong_nem_ra_ngoai(self):
		with patch(
			"frappe.email.doctype.email_account.email_account.EmailAccount.validate",
			side_effect=Exception("smtp hỏng"),
		):
			self.assertEqual(self._run(CONF), "error")
		self.assertTrue(frappe.get_all("Error Log", {"method": ["like", "%NORM-100%"]}))
		self.assertEqual(self._run({**CONF, "use_ssl": 1}), "error")

	def test_NORM100_loi_luu_khong_rollback_giao_dich_cua_migrate(self):
		cur = int(frappe.db.get_single_value("NC Settings", "approval_reminder_days") or 0)
		new = cur + 13  # khác chắc chắn giá trị đang lưu, không phụ thuộc trạng thái CSDL
		frappe.db.set_value("NC Settings", None, "approval_reminder_days", new)  # thay đổi chưa commit
		with patch(
			"frappe.email.doctype.email_account.email_account.EmailAccount.validate",
			side_effect=Exception("smtp hỏng"),
		):
			self.assertEqual(self._run(CONF), "error")
		self.assertEqual(int(frappe.db.get_single_value("NC Settings", "approval_reminder_days")), new)
		self.assertFalse(frappe.db.exists("Email Account", "NormCore"))

	def test_NORM100_status_khong_lo_mat_khau(self):
		self._run(CONF)
		with patch.object(
			frappe.local,
			"conf",
			frappe._dict(
				{
					**frappe.local.conf,
					**CONF,
					"host_name": "https://normcore.example.vn",
					"restart_supervisor_on_update": 1,
				}
			),
		):
			st = email_setup.status()
		for k in ("outgoing_account", "host_name", "scheduler", "email_queue_errors", "ok"):
			self.assertIn(k, st)
		self.assertTrue(st["outgoing_account"]["ok"])
		self.assertTrue(st["host_name"]["ok"])
		self.assertNotIn("password", str(st).lower())
