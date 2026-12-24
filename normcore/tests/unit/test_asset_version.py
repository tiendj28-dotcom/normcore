"""JS/CSS nạp qua hooks mang mã theo nội dung, để trình duyệt không giữ bản cũ sau khi cập nhật."""

import re

from normcore import hooks
from normcore.core.asset_version import versioned


def test_ma_doi_theo_noi_dung(tmp_path):
	js = tmp_path / "js" / "a.js"
	js.parent.mkdir()
	js.write_text("1", encoding="utf-8")
	first = versioned("/assets/normcore/js/a.js", tmp_path)
	assert re.fullmatch(r"/assets/normcore/js/a\.js\?v=[0-9a-f]{10}", first)
	assert versioned("/assets/normcore/js/a.js", tmp_path) == first
	js.write_text("2", encoding="utf-8")
	assert versioned("/assets/normcore/js/a.js", tmp_path) != first


def test_giu_nguyen_bundle_app_khac_va_tep_thieu(tmp_path):
	for path in (
		"x.bundle.js",
		"/assets/frappe/js/a.js",
		"/assets/normcore/js/thieu.js",
		"/assets/normcore/a.js?v=1",
	):
		assert versioned(path, tmp_path) == path


def test_hooks_gan_ma_cho_moi_tep_thuong():
	paths = hooks.app_include_js + hooks.app_include_css
	assert any("nc_chain_bar.js" in p for p in paths)
	for path in paths:
		if ".bundle." not in path:
			assert re.search(r"\?v=[0-9a-f]{10}$", path), path
