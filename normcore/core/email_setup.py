"""Email Account gửi đi mặc định từ site_config.json và kiểm tình trạng email (NORM-100, H-03; FR-NOTI-002).

Bí mật (mật khẩu SMTP) chỉ nằm ở site_config.json của site, không bao giờ ở repo. `ensure_outgoing_account`
chạy ở `after_migrate`, idempotent, không bao giờ ném lỗi ra ngoài (SMTP hỏng không làm hỏng migrate).
"""

import ipaddress
import re
from urllib.parse import urlparse

ACCOUNT_NAME = "NormCore"
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_COMPARE = (
	"email_id",
	"smtp_server",
	"smtp_port",
	"use_tls",
	"use_ssl_for_outgoing",
	"login_id",
	"login_id_is_different",
	"no_smtp_authentication",
	"enable_outgoing",
	"default_outgoing",
	"enable_incoming",
	"always_use_account_email_id_as_sender",
	"always_use_account_name_as_sender_name",
)


def _flag(value) -> int:
	return 1 if str(value or 0).strip().lower() in ("1", "true", "yes") else 0


def account_spec(conf: dict) -> dict | None:
	"""Trường Email Account từ site_config; None khi site chưa cấu hình SMTP. Hàm thuần (TD 3.1)."""
	if not conf.get("mail_server"):
		return None
	email_id = conf.get("auto_email_id") or conf.get("mail_login") or ""
	if not _EMAIL_RE.match(str(email_id)):
		raise ValueError("Thiếu auto_email_id/mail_login hợp lệ")
	use_tls, use_ssl = _flag(conf.get("use_tls")), _flag(conf.get("use_ssl"))
	if use_tls and use_ssl:
		raise ValueError("Chỉ bật một trong use_tls, use_ssl")
	port = int(conf["mail_port"]) if conf.get("mail_port") else (587 if use_tls else 465 if use_ssl else 25)
	login = conf.get("mail_login")
	different = 1 if login and login != email_id else 0
	no_auth = _flag(conf.get("disable_mail_smtp_authentication"))
	password = conf.get("mail_password") or None
	return {
		"email_account_name": conf.get("email_sender_name") or ACCOUNT_NAME,
		"email_id": email_id,
		"smtp_server": conf["mail_server"],
		"smtp_port": port,
		"use_tls": use_tls,
		"use_ssl_for_outgoing": use_ssl,
		"login_id": login if different else None,
		"login_id_is_different": different,
		"no_smtp_authentication": no_auth,
		"password": password,
		"awaiting_password": 1 if (not password and not no_auth) else 0,
		"enable_outgoing": 1,
		"default_outgoing": 1,
		"enable_incoming": 0,
		"service": "",
		"auth_method": "Basic",
		"always_use_account_email_id_as_sender": 1,
		"always_use_account_name_as_sender_name": 1,
	}


def link_base_ok(host_name) -> bool:
	"""host_name là HTTPS và host là tên miền (không phải IP). Hàm thuần (TD 3.3)."""
	if not host_name:
		return False
	u = urlparse(str(host_name))
	if u.scheme != "https" or not u.hostname:
		return False
	try:
		ipaddress.ip_address(u.hostname)
		return False
	except ValueError:
		return True


def ensure_outgoing_account() -> str:
	"""Tạo/cập nhật Email Account gửi đi mặc định từ site_config. Trả skipped|created|updated|unchanged|kept|error."""
	import frappe

	try:
		spec = account_spec(frappe.conf)
	except ValueError as e:
		frappe.log_error(title="NORM-100: cấu hình email gửi đi không hợp lệ", message=str(e))
		return "error"
	if spec is None:
		return "skipped"
	name = spec["email_account_name"]
	sp = "normcore_email_setup"
	frappe.db.savepoint(sp)  # chỉ hoàn tác phần Email Account, không đụng giao dịch của migrate
	try:
		other = frappe.db.exists(
			"Email Account", {"enable_outgoing": 1, "default_outgoing": 1, "name": ("!=", name)}
		)
		if other:
			return "kept"
		if not frappe.db.exists("Email Account", name):
			doc = frappe.get_doc({"doctype": "Email Account", **spec})
			result = "created"
		else:
			doc = frappe.get_doc("Email Account", name)
			changed = any(str(doc.get(k) or 0) != str(spec[k] or 0) for k in _COMPARE if k != "login_id") or (
				doc.login_id or ""
			) != (spec["login_id"] or "")
			pw_same = (
				not spec["password"]
				or doc.get_password("password", raise_exception=False) == spec["password"]
			)
			if not changed and pw_same:
				return "unchanged"
			for k in _COMPARE:
				doc.set(k, spec[k])
			if spec["password"]:
				doc.password = spec["password"]
			doc.awaiting_password = spec["awaiting_password"] if not spec["password"] else 0
			result = "updated"
		doc.flags.ignore_permissions = True
		doc.save() if not doc.is_new() else doc.insert()
		clear_outgoing_cache()
		return result
	except Exception:
		frappe.db.rollback(save_point=sp)
		clear_outgoing_cache()
		frappe.log_error(title="NORM-100: không lưu được Email Account gửi đi")
		return "error"


def clear_outgoing_cache():
	"""Frappe nhớ tài khoản gửi đi trong `frappe.local.outgoing_email_account` suốt tiến trình; xóa để
	`find_outgoing` đọc lại CSDL (sau khi đổi tài khoản, và trong test sau khi rollback)."""
	import frappe

	if hasattr(frappe.local, "outgoing_email_account"):
		del frappe.local.outgoing_email_account
	frappe.cache.delete_value("outgoing_email_account")


def status() -> dict:
	"""Tình trạng email cho người vận hành/QA (`bench execute`). Không trả mật khẩu (TD 3.3)."""
	import frappe
	from frappe.email.doctype.email_account.email_account import EmailAccount
	from frappe.utils import add_days, now_datetime
	from frappe.utils.scheduler import is_scheduler_disabled

	acc = EmailAccount.find_outgoing()
	acc_ok = bool(acc and acc.get("name"))
	since = add_days(now_datetime(), -7)
	errors = frappe.db.count("Email Queue", {"status": "Error", "creation": (">=", since)})
	host = frappe.conf.get("host_name")
	from frappe.utils import get_url

	link = get_url()  # Frappe tự thêm :8000 vào host_name khi không đặt restart_supervisor/systemd_on_update
	out = {
		"outgoing_account": {
			"ok": acc_ok,
			"name": acc.get("name") if acc_ok else None,
			"email_id": acc.get("email_id") if acc_ok else None,
		},
		"host_name": {
			"ok": link_base_ok(host) and link == str(host).rstrip("/"),
			"value": host,
			"link_base": link,
		},
		"scheduler": {"ok": not is_scheduler_disabled()},
		"email_queue_errors": {"ok": errors == 0, "count": errors, "since": str(since)},
	}
	out["ok"] = all(v["ok"] for v in out.values())
	return out
