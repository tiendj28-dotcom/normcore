"""NORM-100 T01: hàm thuần của core/email_setup (tiêu chí 1, 10). Giá trị mật khẩu là giả."""

from unittest import TestCase

from normcore.core.email_setup import account_spec, link_base_ok

BASE = {
	"mail_server": "smtp.example.vn",
	"mail_login": "gui@example.vn",
	"mail_password": "gia-lap",
	"use_tls": 1,
}

_CASE = TestCase()


def _raises():
	return _CASE.assertRaises(ValueError)


def test_account_spec_khong_co_mail_server_la_none():
	assert account_spec({}) is None
	assert account_spec({"mail_server": ""}) is None


def test_account_spec_day_du():
	s = account_spec(BASE)
	assert s["enable_outgoing"] == 1 and s["default_outgoing"] == 1 and s["enable_incoming"] == 0
	assert s["smtp_port"] == 587 and s["smtp_server"] == "smtp.example.vn"
	assert s["email_id"] == "gui@example.vn" and s["login_id"] is None
	assert s["password"] == "gia-lap"
	assert s["email_account_name"] == "NormCore"


def test_account_spec_cong_mac_dinh_theo_ssl_va_khong_ma_hoa():
	assert account_spec({**BASE, "use_tls": 0, "use_ssl": 1})["smtp_port"] == 465
	assert account_spec({**BASE, "use_tls": 0})["smtp_port"] == 25
	assert account_spec({**BASE, "mail_port": "2525"})["smtp_port"] == 2525


def test_account_spec_login_khac_email_va_ten_gui():
	s = account_spec({**BASE, "auto_email_id": "noreply@example.vn", "email_sender_name": "BV"})
	assert s["email_id"] == "noreply@example.vn" and s["login_id"] == "gui@example.vn"
	assert s["login_id_is_different"] == 1 and s["email_account_name"] == "BV"


def test_account_spec_loi_cau_hinh():
	with _raises():
		account_spec({**BASE, "use_ssl": 1})
	with _raises():
		account_spec({"mail_server": "x", "mail_login": "khong-phai-email"})
	with _raises():
		account_spec({"mail_server": "x"})


def test_account_spec_thieu_mat_khau_cho_cho_mat_khau():
	s = account_spec({k: v for k, v in BASE.items() if k != "mail_password"})
	assert s["password"] is None and s["awaiting_password"] == 1


def test_link_base_ok():
	assert link_base_ok("https://normcore.benhvien.vn")
	assert not link_base_ok("http://normcore.benhvien.vn")
	assert not link_base_ok("https://112.213.88.40:8100")
	assert not link_base_ok("")
	assert not link_base_ok(None)
