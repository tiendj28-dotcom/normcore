"""NORM-99 (H-04, NFR-USE-001): ngôn ngữ hệ thống tiếng Việt, khách theo ngôn ngữ hệ thống."""

import random
import unicodedata
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import set_request

from normcore.core import site_locale

_KEYS = ("language", "app_name")


class SiteLocaleBase(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self._ss = {k: frappe.db.get_single_value("System Settings", k) for k in _KEYS}
		self._ws_app = frappe.db.get_single_value("Website Settings", "app_name")
		self._lang = frappe.db.get_default("lang")
		self._vi_enabled = frappe.db.get_value("Language", "vi", "enabled")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.local.request = None
		frappe.local.request_ip = None
		frappe.form_dict.pop("_lang", None)
		for k, v in self._ss.items():
			frappe.db.set_single_value("System Settings", k, v)
		frappe.db.set_single_value("Website Settings", "app_name", self._ws_app)
		frappe.db.set_default("lang", self._lang)
		frappe.db.set_value("Language", "vi", "enabled", self._vi_enabled)
		frappe.clear_cache()
		frappe.local.lang = "vi"
		frappe.db.rollback()

	def _site(self, language="en", app_name=None, ws_app_name=None):
		frappe.db.set_single_value("System Settings", "language", language)
		frappe.db.set_single_value("System Settings", "app_name", app_name)
		frappe.db.set_single_value("Website Settings", "app_name", ws_app_name)
		frappe.db.set_default("lang", language)
		frappe.clear_cache()


class TestPatch(SiteLocaleBase):
	def test_NORM99_patch_dat_vi(self):
		from normcore.patches import set_system_language_vi

		self._site("en")
		set_system_language_vi.execute()
		self.assertEqual(frappe.db.get_single_value("System Settings", "language"), "vi")
		self.assertEqual(frappe.db.get_default("lang"), "vi")
		self.assertEqual(frappe.db.get_single_value("System Settings", "app_name"), "Normcore")
		self.assertEqual(frappe.db.get_value("Language", "vi", "enabled"), 1)

	def test_NORM99_patch_chay_lai_giu_app_name(self):
		self._site("en", app_name="BV An Bình")
		first = site_locale.ensure_site_language()
		second = site_locale.ensure_site_language()
		self.assertEqual(first["language"], ("en", "vi"))
		self.assertEqual(second["language"], ("vi", "vi"))
		self.assertEqual(frappe.db.get_single_value("System Settings", "app_name"), "BV An Bình")
		self.assertEqual(second["app_name"][0], second["app_name"][1])

	def test_NORM99_app_name_website_settings_duoc_giu(self):
		self._site("en", ws_app_name="BV Website")
		site_locale.ensure_site_language()
		self.assertEqual(frappe.db.get_single_value("Website Settings", "app_name"), "BV Website")

	def test_NORM99_app_name_frappe_mac_dinh_doi_thanh_normcore(self):
		self._site("en", app_name="Frappe", ws_app_name="Frappe")
		site_locale.ensure_site_language()
		self.assertEqual(frappe.db.get_single_value("System Settings", "app_name"), "Normcore")
		self.assertEqual(frappe.db.get_single_value("Website Settings", "app_name"), "Normcore")


class TestGuest(SiteLocaleBase):
	def _guest(self, path="/login", headers=None, cookie=None):
		frappe.set_user("Guest")
		kw = {"method": "GET", "path": path, "headers": headers or {}}
		if cookie:
			kw["headers"] = {**kw["headers"], "Cookie": cookie}
		set_request(**kw)
		frappe.local.lang = frappe.translate.get_language()

	def test_NORM99_khach_accept_language_en_dung_vi(self):
		self._site("vi")
		self._guest(headers={"Accept-Language": "en-US,en;q=0.9"})
		self.assertNotEqual(frappe.local.lang, "vi")  # hành vi gốc của Frappe: theo trình duyệt (en-US)
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "vi")

	def test_NORM99_khach_tu_chon_giu_nguyen(self):
		self._site("vi")
		self._guest(headers={"Accept-Language": "en-US"}, cookie="preferred_language=en")
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")
		self._guest(path="/login?_lang=en", headers={"Accept-Language": "en-US"})
		frappe.form_dict._lang = "en"
		frappe.local.lang = "en"
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")
		frappe.form_dict.pop("_lang", None)

	def test_NORM99_nguoi_dung_dang_nhap_khong_doi(self):
		self._site("vi")
		set_request(method="GET", path="/app", headers={"Accept-Language": "en-US"})
		frappe.set_user("Administrator")
		frappe.local.lang = "en"
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")

	def test_NORM99_khong_co_request_khong_lam_gi(self):
		self._site("vi")
		frappe.local.lang = "en"
		frappe.local.request = None
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")
		frappe.local.lang = "vi"

	def test_NORM99_tieu_de_trang_dang_nhap(self):
		self._site("vi")
		frappe.local.lang = "vi"
		ctx = frappe._dict(path="login", title="Login")
		self.assertEqual(site_locale.translate_login_title(ctx).title, frappe._("Login"))
		other = frappe._dict(path="about", title="Login")
		self.assertEqual(site_locale.translate_login_title(other).title, "Login")


_ENGLISH_LABELS = (
	"Password", "Continue", "Login", "Sign In", "Sign Up", "Sign up", "Forgot Password?", "Forgot password?",
	"Reset Password", "Back to Login", "Back to sign in", "Send login link", "Login with Email Link",
	"Don't have an account?", "Frappe", "sinh tố",
)  # fmt: skip


def _visible_text(html: str) -> str:
	"""Văn bản hiển thị: bỏ script/style, giữ <title> và các thuộc tính placeholder/title/aria-label."""
	import re

	html = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
	html = re.sub(r"<a\b[^>]*frappeframework\.com[^>]*>.*?</a>", " ", html, flags=re.S | re.I)
	html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
	attrs = re.findall(r'\b(?:placeholder|title|aria-label)="([^"]*)"', html, flags=re.I)
	text = re.sub(r"<[^>]+>", " ", html)
	return " ".join([text, *attrs])


class TestGuestPages(SiteLocaleBase):
	def _outgoing_account(self):
		"""Site test chưa có tài khoản gửi mặc định; tạo tạm (rollback ở tearDown) để thư vào Email Queue."""
		if frappe.db.exists("Email Account", {"default_outgoing": 1, "enable_outgoing": 1}):
			return
		frappe.get_doc(
			{
				"doctype": "Email Account",
				"email_account_name": "NORM99 Outgoing",
				"email_id": "norm99-out@example.com",
				"enable_outgoing": 1,
				"default_outgoing": 1,
				"smtp_server": "localhost",
				"smtp_port": 25,
				"always_use_account_email_id_as_sender": 1,
			}
		).insert(ignore_permissions=True)
		frappe.clear_cache()

	def _as_guest_en(self, path):
		frappe.set_user("Guest")
		set_request(method="GET", path=path, headers={"Accept-Language": "en-US,en;q=0.9"})
		frappe.local.request_ip = f"10.99.{random.randint(0, 255)}.{random.randint(1, 254)}"  # tránh giới hạn tốc độ còn trong cache
		frappe.local.lang = frappe.translate.get_language()
		site_locale.guest_language()

	def test_NORM99_trang_dang_nhap_khong_con_nhan_tieng_anh(self):
		import re

		from frappe.website.serve import get_response

		site_locale.ensure_site_language()
		self._as_guest_en("/login")
		# CI trả chuỗi dịch ở dạng NFD (dấu tách rời); chuẩn hóa NFC trước khi so khớp
		html = unicodedata.normalize("NFC", frappe.safe_decode(get_response("login").get_data()))
		self.assertIn("Mật khẩu", html)
		self.assertIn("Quên mật khẩu?", html)
		m = re.search(r"<title>(.*?)</title>", html, flags=re.S)
		title = re.sub(r"\s+", " ", m.group(1)).strip() if m else "KHONG-CO-TITLE"
		self.assertIn("Đăng nhập", title)
		# Dòng ghi công "Được xây dựng trên Frappe" ở chân trang (đã dịch) là ghi công khung phần mềm, không phải nhãn
		text = _visible_text(html).replace("Được xây dựng trên", " ")
		found = [w for w in _ENGLISH_LABELS if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", text, flags=re.I)]
		ctx = [
			re.sub(r"\s+", " ", text[max(0, m.start() - 40) : m.end() + 40])
			for w in found
			for m in [re.search(rf"(?<!\w){re.escape(w)}(?!\w)", text, flags=re.I)]
		]
		self.assertEqual(found, [], ctx)

	def test_NORM99_chuoi_js_dang_nhap_co_ban_dich(self):
		import re
		from pathlib import Path

		js = Path(frappe.get_app_path("frappe")) / "templates/includes/login/login.js"
		lines = [ln for ln in js.read_text(encoding="utf-8").splitlines() if not ln.lstrip().startswith("//")]
		pattern = r"""(?<![/\w])_\(\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")"""
		strings = {a or b for a, b in re.findall(pattern, "\n".join(lines))}
		self.assertTrue(strings)
		tr = frappe.translate.get_all_translations("vi")
		missing = sorted(s for s in strings if not tr.get(s) or tr.get(s) == s)
		self.assertEqual(missing, [])

	def test_NORM99_email_dat_lai_mat_khau_tieng_viet(self):
		from frappe.core.doctype.user.user import reset_password

		site_locale.ensure_site_language()
		email = "norm99.reset@example.com"
		self._outgoing_account()
		self._t0 = frappe.utils.now_datetime()
		if not frappe.db.exists("User", email):
			frappe.get_doc(
				{"doctype": "User", "email": email, "first_name": "Norm99", "send_welcome_email": 0}
			).insert(ignore_permissions=True)
		frappe.db.delete("Email Queue", {"reference_name": email})
		self._as_guest_en("/update-password")
		# Gửi thư ngay (now=True) làm Frappe gọi frappe.db.commit(), sẽ chốt luôn dữ liệu chưa commit của module
		# chạy trước và làm các test sau trùng khóa; chặn commit để test này không rò trạng thái.
		with patch.object(frappe.db, "commit"):
			reset_password(email)
		frappe.set_user("Administrator")
		err = frappe.get_all("Error Log", {"creation": (">", self._t0)}, ["method", "error"], limit=1)
		parents = frappe.get_all(
			"Email Queue Recipient", {"recipient": email}, pluck="parent", order_by="creation desc"
		)
		self.assertTrue(parents, err)
		msg = frappe.get_doc("Email Queue", parents[0]).message
		# Frappe che nội dung thư đặt lại mật khẩu ("REDACTED") nên chỉ kiểm được tiêu đề trong tiêu đề MIME
		import email
		from email.header import decode_header, make_header

		subject = str(make_header(decode_header(email.message_from_string(msg)["Subject"])))
		self.assertEqual(subject, "Đặt lại mật khẩu")
		for bad in ("Reset Password", "Click below", "Password Reset"):
			self.assertNotIn(bad, msg)
			self.assertNotIn(bad, subject)
