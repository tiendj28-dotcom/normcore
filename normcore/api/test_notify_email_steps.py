"""NORM-100 T05/T06: email đến đúng người ở từng bước duyệt quy trình và phương án giá (TC-NOTI-01, FR-NOTI-002).
Email Account và host_name là giá trị giả; Email Queue được tạo nhưng không mở kết nối SMTP."""

from unittest.mock import patch
from urllib.parse import quote

import frappe

from normcore.api import access, test_home, test_price_proposal
from normcore.api import procedure_workflow as wf
from normcore.core import email_setup
from normcore.tests.utils import fill_sections, make_base, make_procedure, make_user

HOST = "https://normcore.example.vn"
DT = "NC Clinical Procedure"
PDT = "NC Price Proposal"
CONF = {
	"mail_server": "smtp.example.vn",
	"mail_login": "gui@example.vn",
	"mail_password": "gia-lap",
	"use_tls": 1,
}


def _decoded(raw: str) -> str:
	"""Nội dung thư đã giải mã (quoted-printable/base64) của mọi phần văn bản."""
	import email

	out = []
	for part in email.message_from_string(raw).walk():
		if part.get_content_maintype() == "text":
			out.append(
				(part.get_payload(decode=True) or b"").decode(
					part.get_content_charset() or "utf-8", "replace"
				)
			)
	return "\n".join(out)


class EmailMixin:
	def _email_setup(self):
		for n in frappe.get_all("Email Account", {"default_outgoing": 1}, pluck="name"):
			frappe.db.set_value("Email Account", n, "default_outgoing", 0)
		email_setup.clear_outgoing_cache()
		conf = frappe._dict({**frappe.conf, **CONF, "host_name": HOST, "restart_supervisor_on_update": 1})
		with patch.object(frappe, "conf", conf):
			self.assertEqual(email_setup.ensure_outgoing_account(), "created")
		self._conf = patch.object(
			frappe.local,
			"conf",
			frappe._dict({**frappe.local.conf, "host_name": HOST, "restart_supervisor_on_update": 1}),
		)
		self._conf.start()
		self.addCleanup(self._conf.stop)
		self.addCleanup(email_setup.clear_outgoing_cache)
		# Chỉ xếp hàng, không gửi ngay (frappe test gửi ngay với now=True và commit): không mở SMTP, không commit.
		real = frappe.sendmail

		def queue_only(*a, **kw):
			kw["now"] = False
			return real(*a, **kw)

		for p in (patch("frappe.sendmail", side_effect=queue_only), patch.object(frappe.db, "commit")):
			p.start()
			self.addCleanup(p.stop)
		self._t0 = frappe.utils.now_datetime()
		self._queue_before = set(frappe.get_all("Email Queue", pluck="name"))

	def _new_queue(self, ref):
		"""Email Queue mới có liên kết tới bản ghi `ref`: danh sách (tập người nhận, nội dung)."""
		rows = []
		for q in frappe.get_all("Email Queue", fields=["name", "message"]):
			if q.name in self._queue_before:
				continue
			self._queue_before.add(q.name)
			msg = _decoded(q.message or "")
			if ref not in msg:
				continue
			rcpt = frappe.get_all("Email Queue Recipient", {"parent": q.name}, pluck="recipient")
			rows.append((frozenset(rcpt), msg))
		return rows

	def _assert_mail(self, ref, doctype, expected_users):
		rows = self._new_queue(ref)
		got = frozenset().union(*[r for r, _ in rows]) if rows else frozenset()
		self.assertEqual(got, frozenset(expected_users))
		self.assertEqual(len(rows), len(expected_users))  # mỗi người một email
		for _r, msg in rows:
			# NORM-115 T61 (AMD-NORM115-05): thư mở đúng bản ghi trên /nc thay cho /app
			record = quote(f"{doctype}:{ref}", safe="")
			self.assertIn(f"{HOST}/normcore/home?mo={record}", msg)
		self.assertFalse(frappe.get_all("Email Queue", {"status": "Error", "creation": [">=", self._t0]}))


def _role_users(role):
	names = frappe.get_all("Has Role", {"role": role, "parenttype": "User"}, pluck="parent")
	return {
		u
		for u in frappe.get_all("User", {"name": ["in", names or [""]], "enabled": 1}, pluck="name")
		if u not in ("Administrator", "Guest")
	}


class TestProcedureEmailSteps(EmailMixin, test_home.HomeBase):
	def setUp(self):
		super().setUp()
		self.proc = fill_sections(make_procedure(self.service, test_home.K))
		frappe.db.set_value(DT, self.proc.name, "owner", self.clin)
		self.name = self.proc.name
		self.director = make_user("dir.n100@normcore.test", "NC Director")
		self._email_setup()

	def _do(self, user, action, **kw):
		return test_home._as(user, wf.apply_action, self.name, action, **kw)

	def test_TC_NOTI_01_email_tung_buoc_quy_trinh(self):
		self._do(self.clin, "Gửi duyệt")
		self._assert_mail(self.name, DT, {self.head})
		self._do(self.head, "Đồng ý")
		self._assert_mail(self.name, DT, _role_users("NC Council Member"))
		self._do(self.sec, "Thông qua")
		self._assert_mail(self.name, DT, _role_users("NC Director"))
		self._do(self.director, "Ban hành", decision_no="QĐ-N100", effective_date="2099-01-01")
		self._assert_mail(self.name, DT, {self.clin})

	def test_TC_NOTI_01_email_tung_buoc_quy_trinh_tu_choi(self):
		self._do(self.clin, "Gửi duyệt")
		self._new_queue(self.name)
		self._do(self.head, "Từ chối", reason="Thiếu bước")
		self._assert_mail(self.name, DT, {self.clin})


class TestPriceProposalEmailSteps(EmailMixin, test_price_proposal.ActionCase):
	def setUp(self):
		super().setUp()
		self._email_setup()

	def test_TC_NOTI_01_email_tung_buoc_phuong_an_gia(self):
		self._two_departments()
		name = self._submitted()
		self._assert_mail(name, PDT, {self.head, self.head2})
		self._act(self.head, name, "Xác nhận")
		self.assertEqual(self._new_queue(name), [])
		self._act(self.head2, name, "Xác nhận")
		self._assert_mail(name, PDT, _role_users("NC Director"))
		self._act(self.dir, name, "Phê duyệt")
		self._assert_mail(name, PDT, {self.fin})

	def test_TC_NOTI_01_email_tung_buoc_phuong_an_gia_tu_choi(self):
		name = self._submitted()
		self._new_queue(name)
		self._act(self.head, name, "Từ chối", reason="Giá cao")
		self._assert_mail(name, PDT, {self.fin})
